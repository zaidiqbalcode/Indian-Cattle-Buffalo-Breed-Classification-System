import os
import sys
import time
import hashlib
import uuid
import tempfile
from datetime import datetime
from typing import Optional, Dict, Any, List
import json
import asyncio
from PIL import Image
import numpy as np
import torch
from io import BytesIO

# Add model directory to path
model_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../model'))
sys.path.insert(0, model_dir)

# Import Roboflow model for production use
try:
    from working_roboflow import WorkingRoboflowClassifier
    print(f"✅ Successfully imported Roboflow Classifier from {model_dir}")
    ROBOFLOW_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import Roboflow Classifier: {e}")
    ROBOFLOW_AVAILABLE = False

# Import enhanced classifier as fallback only
try:
    from enhanced_classifier import EnhancedBreedClassifier
    print(f"✅ Successfully imported Enhanced Breed Classifier as fallback")
    ENHANCED_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import Enhanced Classifier: {e}")
    ENHANCED_AVAILABLE = False

# Priority: Roboflow (trained model) > Enhanced Classifier (fallback)
print(f"🎯 System configured to prioritize Roboflow trained model")

from app.models.schemas import (
    PredictionResponse, BreedPrediction, BreedInfo, 
    ModelMetrics, StatisticsResponse
)


class MLService:
    """Service for handling ML model operations with Roboflow integration."""
    
    def __init__(self):
        """
        Initialize the ML service with trained Roboflow model or fallback.
        Priority: Roboflow (trained) > Enhanced Classifier (fallback)
        """
        # Model instances
        self.roboflow_model = None
        self.enhanced_model = None
        self.model_loaded = False
        self.model_type = None  # 'roboflow' or 'enhanced'
        self.load_start_time = time.time()
        
        # Statistics
        self.prediction_count = 0
        self.total_processing_time = 0.0
        self.breed_counts: Dict[str, int] = {}
        self.daily_predictions: Dict[str, int] = {}
        
        # Initialize best available model
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize models with priority: Roboflow > Enhanced Classifier."""
        print("🔄 Initializing ML models...")
        
        # Try Roboflow first (trained model)
        if ROBOFLOW_AVAILABLE:
            roboflow_success = self._load_roboflow_model()
            # Always load Enhanced Classifier as backup even if Roboflow succeeds
            if ENHANCED_AVAILABLE:
                enhanced_success = self._load_enhanced_model()
                if roboflow_success:
                    print("✅ Primary: Roboflow trained model | Fallback: Enhanced Classifier")
                    return
                elif enhanced_success:
                    self.model_type = 'enhanced'  # Override to use Enhanced if Roboflow failed
                    print("⚠️  Using Enhanced Classifier (Roboflow unavailable)")
                    return
        
        # Try Enhanced Classifier only
        if ENHANCED_AVAILABLE and not self.model_loaded:
            enhanced_success = self._load_enhanced_model()
            if enhanced_success:
                print("⚠️  Using Enhanced Classifier only")
                return
        
        raise RuntimeError("No models available! Cannot initialize ML service.")
    
    def _load_roboflow_model(self) -> bool:
        """Load Roboflow trained model."""
        try:
            print("🚀 Loading Roboflow trained model (90.8% accuracy)...")
            
            # Get config
            from roboflow_config import get_roboflow_config, validate_config
            config = get_roboflow_config()
            
            # Validate config
            valid, issues = validate_config()
            if not valid:
                print("❌ Roboflow configuration invalid:")
                for issue in issues:
                    print(f"   {issue}")
                return False
            
            # Create working classifier
            self.roboflow_model = WorkingRoboflowClassifier(
                api_key=config['api_key'],
                project_id=config.get('project_id', 'cattle-classification'),
                model_version=config.get('model_version', 1)
            )
            
            # Setup model
            success = self.roboflow_model.setup()
            if success:
                self.model_loaded = True
                self.model_type = 'roboflow'
                print("✅ Roboflow trained model loaded successfully!")
                print(f"📊 Expected accuracy: {config.get('expected_accuracy', 90.8)}%")
                print(f"📊 Model type: {config.get('model_type', 'YOLOv8')}")
                return True
            else:
                print("❌ Roboflow model setup failed")
                
        except Exception as e:
            print(f"❌ Error loading Roboflow model: {e}")
            import traceback
            traceback.print_exc()
            self.roboflow_model = None
        
        return False
    
    def _load_enhanced_model(self) -> bool:
        """Load Enhanced Breed Classifier as fallback."""
        try:
            if not self.enhanced_model:  # Don't reload if already loaded
                print("🚀 Loading Enhanced Breed Classifier...")
                self.enhanced_model = EnhancedBreedClassifier()
                print("✅ Enhanced Breed Classifier loaded")
            
            # Only set as primary model type if no other model succeeded
            if not self.model_loaded:
                self.model_loaded = True
                self.model_type = 'enhanced'
                
            return True
            
        except Exception as e:
            print(f"❌ Error loading Enhanced Classifier: {e}")
            self.enhanced_model = None
            return False
    
    def _removed_load_local_model(self) -> bool:
        """Load local trained model."""
        try:
            if BreedPredictor is None:
                raise ImportError("BreedPredictor not available")
            
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model file not found: {self.model_path}")
            
            if not os.path.exists(self.class_mapping_path):
                raise FileNotFoundError(f"Class mapping file not found: {self.class_mapping_path}")
            
            print("🔄 Loading local trained model...")
            self.predictor = BreedPredictor(self.model_path, self.class_mapping_path)
            self.model_loaded = True
            self.model_type = 'local'
            print("✅ Local model loaded successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error loading local model: {e}")
            self.predictor = None
        
        return False
    
    def _load_mock_model(self):
        """Load mock model for demonstration."""
        print("⚠️  Loading mock model for demonstration...")
        if LocalBreedClassifier:
            self.roboflow_model = LocalBreedClassifier()
        else:
            # Create a simple mock if LocalBreedClassifier is not available
            class SimpleMock:
                def predict_breed(self, image_path):
                    import random
                    breeds = ['Gir', 'Sahiwal', 'Jersey', 'Holstein_Friesian']
                    breed = random.choice(breeds)
                    confidence = round(random.uniform(0.6, 0.9), 3)
                    return {
                        'success': True,
                        'predictions': [{'breed': breed, 'confidence': confidence}]
                    }
            
            self.roboflow_model = SimpleMock()
        
        self.model_loaded = True
        self.model_type = 'mock'
        print("ℹ️  Mock model ready (for demo purposes)")
    
    def is_model_loaded(self) -> bool:
        """Check if any model is loaded."""
        return self.model_loaded and self.model_type is not None
    
    async def predict_breed(self, image_data: bytes, top_k: int = 3, 
                           confidence_threshold: float = 0.1) -> PredictionResponse:
        """
        Make breed prediction on image data using the best available model.
        
        Args:
            image_data: Raw image bytes
            top_k: Number of top predictions to return
            confidence_threshold: Minimum confidence threshold
            
        Returns:
            PredictionResponse with results
        """
        if not self.is_model_loaded():
            raise RuntimeError("No model loaded")
        
        start_time = time.time()
        
        try:
            # Create temp image file for model processing
            temp_image_path = None
            
            # Use Roboflow if available (trained model), with Enhanced Classifier as reliable fallback
            if self.model_type == 'roboflow' and self.roboflow_model:
                # Save temp image for Roboflow processing
                with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
                    temp_image_path = temp_file.name
                    temp_file.write(image_data)
                
                try:
                    # Use lower confidence threshold for Roboflow to get detections
                    roboflow_threshold = max(0.01, confidence_threshold)
                    
                    print(f"🔍 Calling Roboflow trained model with threshold={roboflow_threshold}")
                    
                    # Roboflow returns dict with predictions
                    result = self.roboflow_model.predict_breed(temp_image_path, confidence_threshold=roboflow_threshold)
                    
                    # Check if Roboflow call was successful AND returned meaningful predictions
                    if result.get('success', False) and result.get('predictions'):
                        predictions_list = result.get('predictions', [])
                        # Filter out empty/zero confidence predictions
                        valid_predictions = [p for p in predictions_list if p.get('confidence', 0) > 0.01]
                        
                        if valid_predictions:
                            predictions = self._convert_roboflow_predictions(result, top_k)
                            print(f"✅ Roboflow trained model returned {len(predictions)} real predictions")
                        else:
                            # Roboflow returned empty predictions, use Enhanced Classifier
                            print(f"⚠️  Roboflow returned only zero-confidence predictions")
                            print(f"🔄 Falling back to Enhanced Classifier for this image")
                            raise RuntimeError("Roboflow predictions invalid, using fallback")
                    else:
                        error_msg = result.get('error', 'No valid predictions')
                        print(f"⚠️  Roboflow issue: {error_msg}")
                        print(f"🔄 Using Enhanced Classifier as fallback")
                        raise RuntimeError(error_msg)
                    
                except RuntimeError:
                    # Fall back to Enhanced Classifier for this prediction
                    if self.enhanced_model:
                        print(f"🔄 Using Enhanced Classifier (fallback)")
                        result = self.enhanced_model.predict_breed(temp_image_path, top_k=top_k)
                        predictions = self._convert_enhanced_predictions(result, top_k)
                        print(f"📊 Enhanced Classifier returned {len(predictions)} predictions")
                    else:
                        raise RuntimeError("Both Roboflow and Enhanced Classifier unavailable")
                        
                finally:
                    # Clean up temp file
                    if temp_image_path and os.path.exists(temp_image_path):
                        os.unlink(temp_image_path)
                        
            elif self.model_type == 'enhanced' and self.enhanced_model:
                # Save temp image for Enhanced Classifier processing
                with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_file:
                    temp_image_path = temp_file.name
                    temp_file.write(image_data)
                
                try:
                    # Enhanced classifier returns List[Tuple[str, float, Dict]] directly
                    result = self.enhanced_model.predict_breed(temp_image_path, top_k=top_k)
                    predictions = self._convert_enhanced_predictions(result, top_k)
                    
                    print(f"⚠️  Enhanced Classifier (rule-based) processed image - {len(predictions)} predictions")
                    
                finally:
                    # Clean up temp file
                    if temp_image_path and os.path.exists(temp_image_path):
                        os.unlink(temp_image_path)
            else:
                raise RuntimeError("No model available for predictions!")
            
            # Filter by confidence threshold
            filtered_predictions = [
                pred for pred in predictions 
                if pred.confidence >= confidence_threshold
            ]
            
            if not filtered_predictions:
                filtered_predictions = predictions[:1]  # Keep at least one
            
            processing_time = time.time() - start_time
            
            # Update statistics
            if filtered_predictions:
                self._update_statistics(filtered_predictions[0].breed, processing_time)
            
            # Generate image ID
            image_id = self._generate_image_id(image_data)
            
            return PredictionResponse(
                predictions=filtered_predictions,
                top_prediction=filtered_predictions[0] if filtered_predictions else None,
                confidence_threshold_met=filtered_predictions[0].confidence >= confidence_threshold if filtered_predictions else False,
                processing_time=processing_time,
                image_id=image_id
            )
            
        except Exception as e:
            # Clean up temp file on error
            if temp_image_path and os.path.exists(temp_image_path):
                os.unlink(temp_image_path)
            
            processing_time = time.time() - start_time
            raise RuntimeError(f"Prediction failed: {str(e)}")
    
    def _convert_enhanced_predictions(self, enhanced_result: List, top_k: int) -> List[BreedPrediction]:
        """Convert Enhanced Classifier prediction format to our format."""
        predictions = []
        
        # Enhanced classifier returns List[Tuple[str, float, Dict]]
        if enhanced_result and isinstance(enhanced_result, list):
            for i, (breed_name, confidence, breed_info) in enumerate(enhanced_result[:top_k]):
                predictions.append(BreedPrediction(
                    breed=breed_name,
                    confidence=confidence,
                    rank=i + 1
                ))
        
        return predictions
    
    def _convert_roboflow_predictions(self, roboflow_result: Dict, top_k: int) -> List[BreedPrediction]:
        """Convert Roboflow prediction format to our format."""
        predictions = []
        
        if roboflow_result.get('success') and roboflow_result.get('predictions'):
            print(f"📊 Converting {len(roboflow_result['predictions'])} Roboflow predictions")
            
            for i, pred in enumerate(roboflow_result['predictions'][:top_k]):
                breed_name = pred.get('breed', 'Unknown')
                confidence = pred.get('confidence', 0.0)
                
                print(f"   {i+1}. {breed_name}: {confidence:.1%}")
                
                predictions.append(BreedPrediction(
                    breed=breed_name,
                    confidence=confidence,
                    rank=i + 1
                ))
        else:
            print(f"⚠️  Roboflow result was not successful or had no predictions")
        
        return predictions
    
    def _removed_mock_prediction(self, top_k: int = 3, confidence_threshold: float = 0.1, image_data: bytes = None) -> PredictionResponse:
        """
        Generate consistent mock prediction for demo purposes when model is not available.
        Uses image hash to ensure same image always gets same prediction.
        """
        # Use image hash as seed for consistent results
        if image_data:
            import hashlib
            image_hash = hashlib.md5(image_data).hexdigest()
            seed = int(image_hash[:8], 16) % (2**31)  # Convert to int for seeding
        else:
            seed = 12345  # Default seed
            
        import random
        random.seed(seed)  # Seed for consistent results
        
        # Mock breed data - common Indian cattle and buffalo breeds
        mock_breeds = [
            ("Gir", 0.87),
            ("Sahiwal", 0.82),
            ("Red_Sindhi", 0.78),
            ("Tharparkar", 0.75),
            ("Hariana", 0.71),
            ("Ongole", 0.68),
            ("Kankrej", 0.64),
            ("Hallikar", 0.60),
            ("Deoni", 0.58),
            ("Amritmahal", 0.55),
            ("Murrah", 0.92),  # Buffalo
            ("Nili_Ravi", 0.88),
            ("Jaffrabadi", 0.84)
        ]
        
        # Select breeds based on seeded random (consistent for same image)
        selected_breeds = random.sample(mock_breeds, min(top_k, len(mock_breeds)))
        
        # Sort by confidence descending and adjust consistently
        selected_breeds.sort(key=lambda x: x[1], reverse=True)
        
        predictions = []
        for i, (breed, base_conf) in enumerate(selected_breeds):
            # Add consistent "randomness" based on seed
            confidence_adjustment = (random.random() - 0.5) * 0.15  # -0.075 to +0.075
            confidence = base_conf + confidence_adjustment
            confidence = max(0.15, min(0.95, confidence))  # Keep in reasonable range
            
            predictions.append(BreedPrediction(
                breed=breed,
                confidence=round(confidence, 3),
                rank=i + 1
            ))
        
        # Consistent processing time based on image
        processing_time = 0.5 + (seed % 1000) / 1000.0 * 1.5  # 0.5 to 2.0 seconds
        
        # Generate consistent image ID
        if image_data:
            image_id = f"demo_{image_hash[:12]}"
        else:
            image_id = f"demo_unknown_{seed}"
        
        # Update mock statistics
        self.prediction_count += 1
        self.total_processing_time += processing_time
        
        # Filter by confidence threshold
        filtered_predictions = [
            pred for pred in predictions 
            if pred.confidence >= confidence_threshold
        ]
        
        if not filtered_predictions:
            filtered_predictions = predictions[:1]  # Keep at least one
        
        return PredictionResponse(
            predictions=filtered_predictions,
            top_prediction=filtered_predictions[0],
            confidence_threshold_met=filtered_predictions[0].confidence >= confidence_threshold,
            processing_time=round(processing_time, 3),
            image_id=image_id
        )
    
    def _get_mock_breed_info(self, breed_name: str) -> Optional[BreedInfo]:
        """Get mock breed information for demo purposes."""
        mock_breeds = {
            "Gir": {
                "name": "Gir",
                "type": "cattle",
                "origin": "Gujarat, India",
                "description": "The Gir or Gyr is one of the principal Zebu breeds originating in India. It is a hardy breed with good disease resistance and heat tolerance.",
                "primary_use": "dual_purpose",
                "characteristics": ["Distinctive lyre-shaped horns", "Drooping ears", "Convex forehead", "Red and white coloring"],
                "average_weight": {"male": 550.0, "female": 385.0},
                "milk_yield": "1200-1800 kg per lactation"
            },
            "Sahiwal": {
                "name": "Sahiwal",
                "type": "cattle",
                "origin": "Punjab, Pakistan/India",
                "description": "The Sahiwal is one of the best dairy breeds of zebu cattle, known for high milk production and disease resistance.",
                "primary_use": "dairy",
                "characteristics": ["Reddish dun color", "Loose skin", "Large dewlap", "Medium-sized horns"],
                "average_weight": {"male": 450.0, "female": 300.0},
                "milk_yield": "2200-2700 kg per lactation"
            },
            "Murrah": {
                "name": "Murrah",
                "type": "buffalo",
                "origin": "Haryana, India",
                "description": "The Murrah is the most popular buffalo breed, known for its high milk production and adaptability.",
                "primary_use": "dairy",
                "characteristics": ["Jet black color", "Curled horns", "Wall-shaped eyes", "Heavy body"],
                "average_weight": {"male": 550.0, "female": 450.0},
                "milk_yield": "1800-2500 kg per lactation"
            }
        }
        
        if breed_name in mock_breeds:
            return BreedInfo(**mock_breeds[breed_name])
        
        # Return generic info for unknown breeds
        return BreedInfo(
            name=breed_name,
            type="cattle",
            origin="India",
            description=f"The {breed_name} is an Indian cattle breed known for its adaptability to local conditions.",
            primary_use="dual_purpose",
            characteristics=["Hardy", "Disease resistant", "Heat tolerant"],
            average_weight={"male": 400.0, "female": 300.0},
            milk_yield="1000-1500 kg per lactation"
        )
    
    def _generate_image_id(self, image_data: bytes) -> str:
        """Generate unique ID for image."""
        hash_obj = hashlib.md5(image_data)
        image_hash = hash_obj.hexdigest()
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"{timestamp}_{image_hash[:8]}"
    
    def _update_statistics(self, breed: str, processing_time: float):
        """Update prediction statistics."""
        self.prediction_count += 1
        self.total_processing_time += processing_time
        
        # Update breed counts
        if breed in self.breed_counts:
            self.breed_counts[breed] += 1
        else:
            self.breed_counts[breed] = 1
        
        # Update daily counts
        today = datetime.now().strftime('%Y-%m-%d')
        if today in self.daily_predictions:
            self.daily_predictions[today] += 1
        else:
            self.daily_predictions[today] = 1
    
    def get_supported_breeds(self) -> List[str]:
        """Get list of supported breed names."""
        if not self.is_model_loaded():
            raise RuntimeError("No model loaded!")
        
        if self.model_type == 'enhanced' and self.enhanced_model:
            return list(self.enhanced_model.breed_database.keys())
        elif self.model_type == 'roboflow':
            # Return common breeds for Roboflow model
            return ['Gir', 'Sahiwal', 'Red_Sindhi', 'Tharparkar', 'Hariana', 'Ongole', 'Kankrej',
                   'Hallikar', 'Deoni', 'Amritmahal', 'Jersey', 'Holstein_Friesian',
                   'Murrah', 'Nili_Ravi', 'Jaffrabadi', 'Mehsana']
        
        return []
    
    def get_breed_info(self, breed_name: str) -> Optional[BreedInfo]:
        """Get information about a specific breed."""
        if not self.is_model_loaded():
            raise RuntimeError("No model loaded!")
        
        # Try to get from Enhanced Classifier database if available
        if self.enhanced_model and breed_name in self.enhanced_model.breed_database:
            breed_data = self.enhanced_model.breed_database[breed_name]
            return BreedInfo(
                name=breed_name,
                type=breed_data.get('type', 'cattle'),
                origin=breed_data.get('origin', 'India'),
                description=breed_data.get('description', f'The {breed_name} is an Indian cattle breed.'),
                primary_use=breed_data.get('primary_use', 'dual_purpose'),
                characteristics=breed_data.get('characteristics', []),
                average_weight=breed_data.get('average_weight', {'male': 400.0, 'female': 300.0}),
                milk_yield=breed_data.get('milk_yield', '1000-1500 kg per lactation')
            )
        
        # Return generic info for breeds not in database
        return BreedInfo(
            name=breed_name,
            type='cattle',
            origin='India',
            description=f'The {breed_name} is an Indian cattle breed known for its adaptability to local conditions.',
            primary_use='dual_purpose',
            characteristics=['Hardy', 'Disease resistant', 'Adapted to tropical climate'],
            average_weight={'male': 400.0, 'female': 300.0},
            milk_yield='1000-1500 kg per lactation'
        )
    
    def get_all_breeds_info(self) -> List[BreedInfo]:
        """Get information about all supported breeds."""
        if not self.is_model_loaded():
            return []
        
        breeds_info = []
        for breed_name in self.get_supported_breeds():
            breed_info = self.get_breed_info(breed_name)
            if breed_info:
                breeds_info.append(breed_info)
        
        return breeds_info
    
    def get_model_metrics(self) -> ModelMetrics:
        """Get model performance metrics."""
        if not self.is_model_loaded():
            raise RuntimeError("Model not loaded")
        
        # Calculate average inference time
        avg_inference_time = 0.0
        if self.prediction_count > 0:
            avg_inference_time = (self.total_processing_time / self.prediction_count) * 1000  # Convert to ms
        
        # Get model-specific information
        if self.model_type == 'roboflow':
            return ModelMetrics(
                model_name='Roboflow YOLOv8 Cattle Classifier',
                total_parameters=3000000,  # Approximate for YOLOv8
                trainable_parameters=3000000,
                model_size_mb=6.2,  # Approximate
                inference_time_ms=avg_inference_time if avg_inference_time > 0 else 500.0,
                supported_image_formats=['jpg', 'jpeg', 'png', 'bmp'],
                input_resolution='640x640'
            )
        elif self.model_type == 'enhanced':
            return ModelMetrics(
                model_name='Enhanced Rule-Based Classifier',
                total_parameters=0,  # Rule-based, no parameters
                trainable_parameters=0,
                model_size_mb=0.1,
                inference_time_ms=avg_inference_time if avg_inference_time > 0 else 100.0,
                supported_image_formats=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
                input_resolution='224x224'
            )
        
        raise RuntimeError("Unknown model type")
    
    def get_statistics(self) -> StatisticsResponse:
        """Get service statistics."""
        # Get today's predictions
        today = datetime.now().strftime('%Y-%m-%d')
        predictions_today = self.daily_predictions.get(today, 0)
        
        # Get most predicted breed
        most_predicted_breed = None
        if self.breed_counts:
            most_predicted_breed = max(self.breed_counts, key=self.breed_counts.get)
        
        # Calculate average confidence and processing time
        avg_confidence = 0.0  # This would need to be tracked separately
        avg_processing_time = 0.0
        if self.prediction_count > 0:
            avg_processing_time = self.total_processing_time / self.prediction_count
        
        return StatisticsResponse(
            total_predictions=self.prediction_count,
            predictions_today=predictions_today,
            most_predicted_breed=most_predicted_breed,
            average_confidence=avg_confidence,
            average_processing_time=avg_processing_time,
            breed_prediction_counts=self.breed_counts.copy()
        )
    
    def get_uptime(self) -> float:
        """Get service uptime in seconds."""
        return time.time() - self.load_start_time
    
    def validate_image(self, image_data: bytes) -> bool:
        """Validate if image data is valid."""
        try:
            image = Image.open(BytesIO(image_data))
            # Basic validation
            if image.size[0] < 32 or image.size[1] < 32:
                return False
            if image.size[0] > 4096 or image.size[1] > 4096:
                return False
            return True
        except Exception:
            return False


# Global ML service instance
ml_service: Optional[MLService] = None


def get_ml_service() -> MLService:
    """Get the global ML service instance."""
    global ml_service
    if ml_service is None:
        raise RuntimeError("ML service not initialized")
    return ml_service


def initialize_ml_service():
    """Initialize the global ML service with best available model."""
    global ml_service
    ml_service = MLService()