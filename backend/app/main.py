import os
import sys
import time
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

# Import application modules
from app.models.schemas import (
    PredictionResponse, PredictionRequest, BreedInfo, BreedListResponse,
    HealthResponse, StatisticsResponse, ModelMetrics, ErrorResponse
)
from app.services.ml_service import initialize_ml_service, get_ml_service
from app.database.database import get_db_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add model directory to path for configuration
model_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../model'))
sys.path.insert(0, model_dir)

try:
    from roboflow_config import get_roboflow_config, validate_config
except ImportError:
    logger.warning("Roboflow configuration not available")
    get_roboflow_config = lambda: {}
    validate_config = lambda: (False, [])

# Configuration
MODEL_PATH = os.getenv("MODEL_PATH", "../model/saved_models/best_model.pth")
CLASS_MAPPING_PATH = os.getenv("CLASS_MAPPING_PATH", "../model/saved_models/class_mapping.json")
ROBOFLOW_API_KEY = os.getenv("ROBOFLOW_API_KEY", None)
UPLOAD_DIR = "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff"}

# Ensure upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Application startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    # Startup
    logger.info("Starting up Breed Classification API...")
    
    try:
        # Check Roboflow configuration
        roboflow_config = get_roboflow_config()
        config_valid, config_issues = validate_config()
        
        if config_valid:
            logger.info("✅ Roboflow configuration valid")
            roboflow_api_key = roboflow_config.get("api_key", ROBOFLOW_API_KEY)
        else:
            logger.warning("⚠️  Roboflow configuration issues:")
            for issue in config_issues:
                logger.warning(f"   {issue}")
            roboflow_api_key = None
        
        # Initialize ML service with ONLY Enhanced Classifier
        logger.info("🎯 Initializing ML Service with best available model")
        logger.info("📊 Priority: Roboflow (trained) > Enhanced Classifier (fallback)")
        
        initialize_ml_service()  # No parameters needed
        ml_service = get_ml_service()
        
        if ml_service.is_model_loaded():
            logger.info(f"✅ Enhanced Breed Classifier loaded successfully (Type: {ml_service.model_type})")
            logger.info(f"📊 Supported breeds: {len(ml_service.get_supported_breeds())}")
        else:
            logger.error("❌ CRITICAL: Enhanced Breed Classifier failed to load!")
            raise RuntimeError("Enhanced Breed Classifier is required - no fallbacks available!")
        
        # Initialize database service
        db_service = get_db_service()
        logger.info("Database service initialized")
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")

# Create FastAPI app
app = FastAPI(
    title="Indian Cattle & Buffalo Breed Classification API",
    description="AI-powered API for identifying Indian cattle and buffalo breeds from images",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (create directory if it doesn't exist)
import os
static_dir = "static"
if not os.path.exists(static_dir):
    os.makedirs(static_dir)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Application start time for uptime calculation
app_start_time = time.time()


# Utility functions
def validate_file(file: UploadFile) -> bool:
    """Validate uploaded file."""
    # Check file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        return False
    
    # Check file size (this is approximate)
    if hasattr(file.file, 'seek'):
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Seek back to beginning
        if file_size > MAX_FILE_SIZE:
            return False
    
    return True


def generate_error_response(error_type: str, message: str, detail: str = None) -> ErrorResponse:
    """Generate standardized error response."""
    return ErrorResponse(
        error=error_type,
        message=message,
        detail=detail,
        timestamp=datetime.now()
    )


# API Endpoints

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with basic API information."""
    return {
        "message": "Indian Cattle & Buffalo Breed Classification API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    try:
        ml_service = get_ml_service()
        uptime = time.time() - app_start_time
        
        return HealthResponse(
            status="healthy",
            version="1.0.0",
            model_loaded=ml_service.is_model_loaded(),
            model_type=ml_service.model_type,
            supported_breeds=len(ml_service.get_supported_breeds()) if ml_service.is_model_loaded() else 0,
            uptime_seconds=uptime
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service unhealthy: {str(e)}"
        )


@app.post("/predict", response_model=PredictionResponse)
async def predict_breed(
    file: UploadFile = File(..., description="Image file to classify"),
    top_k: int = Query(3, ge=1, le=10, description="Number of top predictions to return"),
    confidence_threshold: float = Query(0.1, ge=0.0, le=1.0, description="Minimum confidence threshold")
):
    """
    Predict the breed of cattle/buffalo from an uploaded image.
    
    Args:
        file: Image file (JPG, PNG, BMP, TIFF)
        top_k: Number of top predictions to return (1-10)
        confidence_threshold: Minimum confidence threshold (0.0-1.0)
    
    Returns:
        PredictionResponse with breed predictions and metadata
    """
    try:
        # Get ML service
        ml_service = get_ml_service()
        
        # Check if any model is available (including mock)
        if not ml_service.is_model_loaded() and ml_service.model_type is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="No model available - service starting up"
            )
        
        # Validate file
        if not validate_file(file):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file. Supported formats: {', '.join(ALLOWED_EXTENSIONS)}. Max size: {MAX_FILE_SIZE // (1024*1024)}MB"
            )
        
        # Read file data
        file_data = await file.read()
        
        # Validate image data
        if not ml_service.validate_image(file_data):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or corrupted image file"
            )
        
        # Make prediction
        result = await ml_service.predict_breed(
            file_data, 
            top_k=top_k, 
            confidence_threshold=confidence_threshold
        )
        
        # Log prediction to database
        try:
            db_service = get_db_service()
            top_k_results = [
                {"breed": pred.breed, "confidence": pred.confidence, "rank": pred.rank}
                for pred in result.predictions
            ]
            
            db_service.log_prediction(
                prediction_id=result.image_id,
                breed=result.top_prediction.breed,
                confidence=result.top_prediction.confidence,
                processing_time=result.processing_time,
                image_hash=result.image_id.split('_')[-1],
                top_k_results=top_k_results,
                confidence_met=result.confidence_threshold_met
            )
        except Exception as e:
            logger.warning(f"Failed to log prediction: {e}")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.get("/breeds", response_model=BreedListResponse)
async def get_breeds(
    breed_type: Optional[str] = Query(None, description="Filter by type: 'cattle' or 'buffalo'")
):
    """
    Get list of all supported breeds with their information.
    
    Args:
        breed_type: Optional filter by animal type ('cattle' or 'buffalo')
    
    Returns:
        BreedListResponse with list of breeds and counts
    """
    try:
        db_service = get_db_service()
        all_breeds = db_service.get_all_breeds_metadata()
        
        # Filter by type if specified
        if breed_type:
            breed_type = breed_type.lower()
            if breed_type not in ['cattle', 'buffalo']:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="breed_type must be 'cattle' or 'buffalo'"
                )
            all_breeds = [breed for breed in all_breeds if breed.type == breed_type]
        
        # Count by type
        cattle_count = sum(1 for breed in all_breeds if breed.type == 'cattle')
        buffalo_count = sum(1 for breed in all_breeds if breed.type == 'buffalo')
        
        return BreedListResponse(
            breeds=all_breeds,
            total_count=len(all_breeds),
            cattle_count=cattle_count,
            buffalo_count=buffalo_count
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting breeds: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get breeds: {str(e)}"
        )


@app.get("/breeds/{breed_name}", response_model=BreedInfo)
async def get_breed_info(breed_name: str):
    """
    Get detailed information about a specific breed.
    
    Args:
        breed_name: Name of the breed
        
    Returns:
        BreedInfo with detailed breed information
    """
    try:
        db_service = get_db_service()
        breed_info = db_service.get_breed_metadata(breed_name)
        
        if not breed_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Breed '{breed_name}' not found"
            )
        
        return breed_info
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting breed info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get breed info: {str(e)}"
        )


@app.get("/statistics", response_model=StatisticsResponse)
async def get_statistics():
    """
    Get API usage statistics.
    
    Returns:
        StatisticsResponse with usage statistics
    """
    try:
        ml_service = get_ml_service()
        db_service = get_db_service()
        
        # Get statistics from database
        db_stats = db_service.get_prediction_stats()
        breed_counts = db_service.get_breed_prediction_counts()
        
        return StatisticsResponse(
            total_predictions=db_stats['total_predictions'],
            predictions_today=db_stats['predictions_today'],
            most_predicted_breed=db_stats['most_predicted_breed'],
            average_confidence=db_stats['average_confidence'],
            average_processing_time=db_stats['average_processing_time'],
            breed_prediction_counts=breed_counts
        )
        
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get statistics: {str(e)}"
        )


@app.get("/model/metrics", response_model=ModelMetrics)
async def get_model_metrics():
    """
    Get ML model metrics and information.
    
    Returns:
        ModelMetrics with model performance information
    """
    try:
        ml_service = get_ml_service()
        
        if not ml_service.is_model_loaded():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="ML model is not available"
            )
        
        return ml_service.get_model_metrics()
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting model metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get model metrics: {str(e)}"
        )


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    error_response = generate_error_response(
        error_type="HTTPException",
        message=exc.detail,
        detail=f"Status: {exc.status_code}"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.model_dump(mode='json')
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    error_response = generate_error_response(
        error_type="InternalServerError",
        message="An unexpected error occurred",
        detail=str(exc)
    )
    return JSONResponse(
        status_code=500,
        content=error_response.model_dump(mode='json')
    )


# Development server
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )