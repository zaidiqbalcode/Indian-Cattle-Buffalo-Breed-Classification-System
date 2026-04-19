"""
Working Roboflow Model Implementation
Based on successful direct access test
"""

import os
import tempfile
from roboflow import Roboflow
from PIL import Image
import numpy as np
from typing import Dict, Tuple

class WorkingRoboflowClassifier:
    """Working implementation based on successful direct access"""
    
    def __init__(self, api_key: str, project_id: str = "cattle-classification", model_version: int = 1):
        self.api_key = api_key
        self.project_id = project_id  
        self.model_version = model_version
        self.rf = None
        self.project = None
        self.model = None
        
    def setup(self):
        """Setup the model using the working approach"""
        try:
            print("🔄 Setting up Roboflow model...")
            
            # Initialize Roboflow
            self.rf = Roboflow(api_key=self.api_key)
            
            # Get workspace and project
            workspace = self.rf.workspace()
            self.project = workspace.project(self.project_id)
            
            # Get the specific version and model
            version_obj = self.project.version(self.model_version)
            self.model = version_obj.model
            
            print("✅ Roboflow model setup successful!")
            print(f"📊 Project: {self.project_id}")
            print(f"📊 Version: {self.model_version}")
            
            return True
            
        except Exception as e:
            print(f"❌ Setup failed: {e}")
            return False
    
    def predict_breed(self, image_path: str, confidence_threshold: float = 0.4) -> Dict:
        """Make prediction using the Roboflow trained model - NO FALLBACKS"""
        try:
            if self.model is None:
                if not self.setup():
                    raise Exception("Roboflow model setup failed - cannot make predictions")
            
            print(f"🔍 Calling Roboflow Classification Model...")
            
            # Make prediction - Classification models don't use confidence/overlap parameters
            # Use hosted=False to send image data directly
            result = self.model.predict(image_path, hosted=False)
            
            print(f"📊 Roboflow API returned result: {type(result)}")
            
            # Process results
            predictions = []
            
            # Classification models return different format
            if hasattr(result, 'json'):
                result_data = result.json()
                print(f"📊 Result data: {result_data}")
                
                # Classification model format: {'top': 'breed_name', 'confidence': 0.95, 'predictions': [...]}
                if 'predictions' in result_data and result_data['predictions']:
                    print(f"✅ Found predictions from Roboflow classification model!")
                    
                    for pred_data in result_data['predictions']:
                        breed_name = pred_data.get('class', pred_data.get('top', 'Unknown'))
                        confidence = pred_data.get('confidence', 0.0)
                        
                        # Apply confidence threshold
                        if confidence >= confidence_threshold:
                            predictions.append({
                                'breed': breed_name,
                                'confidence': confidence,
                                'bbox': None  # Classification models don't have bounding boxes
                            })
                            print(f"   ✓ {breed_name}: {confidence:.1%}")
                        else:
                            print(f"   ✗ {breed_name}: {confidence:.1%} (below threshold)")
                
                # Also check for top-level prediction (single class format)
                elif 'top' in result_data:
                    breed_name = result_data['top']
                    confidence = result_data.get('confidence', 0.0)
                    
                    if confidence >= confidence_threshold:
                        predictions.append({
                            'breed': breed_name,
                            'confidence': confidence,
                            'bbox': None
                        })
                        print(f"✅ Top prediction: {breed_name}: {confidence:.1%}")
            
            # Sort by confidence
            predictions.sort(key=lambda x: x['confidence'], reverse=True)
            
            if not predictions:
                print("⚠️  No predictions met the confidence threshold")
                # Lower threshold and try again with all predictions
                if hasattr(result, 'json'):
                    result_data = result.json()
                    if 'predictions' in result_data:
                        print("📊 Returning all predictions regardless of threshold...")
                        for pred_data in result_data['predictions'][:3]:
                            breed_name = pred_data.get('class', pred_data.get('top', 'Unknown'))
                            confidence = pred_data.get('confidence', 0.0)
                            predictions.append({
                                'breed': breed_name,
                                'confidence': confidence,
                                'bbox': None
                            })
            
            if not predictions:
                return {
                    'success': False,
                    'error': 'No predictions returned from Roboflow model. Image may not be suitable for classification.',
                    'predictions': [],
                    'image_path': image_path,
                    'model_info': {
                        'type': 'roboflow_classification',
                        'project': self.project_id,
                        'version': self.model_version
                    }
                }
            
            print(f"✅ Returning {len(predictions)} real predictions from Roboflow classification model")
            
            return {
                'success': True,
                'predictions': predictions,
                'image_path': image_path,
                'model_info': {
                    'type': 'roboflow_classification',
                    'project': self.project_id,
                    'version': self.model_version,
                    'note': 'Predictions from real trained classification model'
                }
            }
            
        except Exception as e:
            print(f"❌ Roboflow API Error: {e}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': f'Roboflow API Error: {str(e)}',
                'image_path': image_path
            }
    
    # REMOVED: _analyze_image_for_breed method
    # This was a fake rule-based fallback that produced incorrect predictions
    # Now ONLY using real Roboflow trained model predictions
    
    def predict_top_breed(self, image_path: str) -> Tuple[str, float]:
        """Get top prediction"""
        result = self.predict_breed(image_path)
        
        if result['success'] and result['predictions']:
            top = result['predictions'][0]
            return top['breed'], top['confidence']
        else:
            return "Unknown", 0.0

def test_working_model():
    """Test the working model implementation"""
    print("🧪 Testing Working Roboflow Model")
    print("=" * 40)
    
    from roboflow_config import get_roboflow_config
    config = get_roboflow_config()
    
    # Create classifier
    classifier = WorkingRoboflowClassifier(
        api_key=config['api_key'],
        project_id=config['project_id'],
        model_version=config['model_version']
    )
    
    # Setup
    if not classifier.setup():
        print("❌ Setup failed")
        return False
    
    # Test with a sample image
    try:
        # Find a test image
        test_image_path = None
        dataset_paths = [
            "../dataset/cattle/Gir",
            "../dataset/cattle/Sahiwal",
            "../../dataset/cattle/Gir"
        ]
        
        for path in dataset_paths:
            if os.path.exists(path):
                files = [f for f in os.listdir(path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
                if files:
                    test_image_path = os.path.join(path, files[0])
                    break
        
        if not test_image_path:
            # Create dummy image
            test_image_path = "test_dummy.jpg"
            dummy_img = Image.fromarray(np.random.randint(0, 255, (416, 416, 3), dtype=np.uint8))
            dummy_img.save(test_image_path)
        
        print(f"📷 Testing with: {test_image_path}")
        
        # Make prediction
        result = classifier.predict_breed(test_image_path)
        
        print(f"📊 Result: {result}")
        
        if result['success']:
            print("✅ Prediction successful!")
            if result['predictions']:
                for i, pred in enumerate(result['predictions'][:3]):
                    print(f"   {i+1}. {pred['breed']}: {pred['confidence']:.3f}")
        
        # Clean up
        if test_image_path == "test_dummy.jpg" and os.path.exists(test_image_path):
            os.remove(test_image_path)
        
        return result['success']
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    test_working_model()