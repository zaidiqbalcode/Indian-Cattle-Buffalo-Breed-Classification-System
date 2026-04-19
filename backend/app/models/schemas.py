from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class PredictionRequest(BaseModel):
    """Request model for breed prediction."""
    top_k: int = Field(default=3, ge=1, le=10, description="Number of top predictions to return")
    confidence_threshold: float = Field(default=0.1, ge=0.0, le=1.0, description="Minimum confidence threshold")


class BreedPrediction(BaseModel):
    """Model for a single breed prediction."""
    breed: str = Field(description="Breed name")
    confidence: float = Field(description="Prediction confidence (0-1)")
    rank: int = Field(description="Rank of this prediction (1-based)")


class PredictionResponse(BaseModel):
    """Response model for breed prediction."""
    predictions: List[BreedPrediction] = Field(description="List of breed predictions")
    top_prediction: BreedPrediction = Field(description="Top prediction")
    confidence_threshold_met: bool = Field(description="Whether top prediction meets confidence threshold")
    processing_time: float = Field(description="Processing time in seconds")
    image_id: Optional[str] = Field(default=None, description="Unique identifier for the processed image")


class BreedInfo(BaseModel):
    """Model for breed information."""
    name: str = Field(description="Breed name")
    type: str = Field(description="Animal type (cattle or buffalo)")
    origin: str = Field(description="Geographic origin")
    description: str = Field(description="Breed description")
    primary_use: str = Field(description="Primary use (dairy, draft, dual_purpose)")
    characteristics: List[str] = Field(description="Key characteristics")
    average_weight: Optional[Dict[str, float]] = Field(default=None, description="Average weight (male/female)")
    milk_yield: Optional[str] = Field(default=None, description="Average milk yield")
    image_url: Optional[str] = Field(default=None, description="Reference image URL")


class BreedListResponse(BaseModel):
    """Response model for breed listing."""
    breeds: List[BreedInfo] = Field(description="List of supported breeds")
    total_count: int = Field(description="Total number of breeds")
    cattle_count: int = Field(description="Number of cattle breeds")
    buffalo_count: int = Field(description="Number of buffalo breeds")


class PredictionHistory(BaseModel):
    """Model for prediction history entry."""
    id: str = Field(description="Unique prediction ID")
    timestamp: datetime = Field(description="Prediction timestamp")
    top_prediction: BreedPrediction = Field(description="Top prediction made")
    confidence_met: bool = Field(description="Whether confidence threshold was met")
    processing_time: float = Field(description="Processing time in seconds")
    image_hash: Optional[str] = Field(default=None, description="Hash of the input image")


class ErrorResponse(BaseModel):
    """Model for error responses."""
    error: str = Field(description="Error type")
    message: str = Field(description="Error message")
    detail: Optional[str] = Field(default=None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")


class HealthResponse(BaseModel):
    """Model for health check response."""
    status: str = Field(description="Service status")
    version: str = Field(description="API version")
    model_loaded: bool = Field(description="Whether ML model is loaded")
    model_type: Optional[str] = Field(description="Type of loaded model", default=None)
    supported_breeds: int = Field(description="Number of supported breeds")
    uptime_seconds: float = Field(description="Service uptime in seconds")


class StatisticsResponse(BaseModel):
    """Model for API statistics response."""
    total_predictions: int = Field(description="Total number of predictions made")
    predictions_today: int = Field(description="Predictions made today")
    most_predicted_breed: Optional[str] = Field(description="Most frequently predicted breed")
    average_confidence: float = Field(description="Average confidence of predictions")
    average_processing_time: float = Field(description="Average processing time")
    breed_prediction_counts: Dict[str, int] = Field(description="Prediction count per breed")


class ModelMetrics(BaseModel):
    """Model for ML model metrics."""
    model_name: str = Field(description="Model architecture name")
    total_parameters: int = Field(description="Total model parameters")
    trainable_parameters: int = Field(description="Trainable model parameters")
    model_size_mb: float = Field(description="Model size in megabytes")
    inference_time_ms: float = Field(description="Average inference time in milliseconds")
    supported_image_formats: List[str] = Field(description="Supported image formats")
    input_resolution: str = Field(description="Expected input image resolution")