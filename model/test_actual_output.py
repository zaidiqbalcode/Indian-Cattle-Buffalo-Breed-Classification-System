"""
Test actual Roboflow model output to see what it really detects
"""

import os
from roboflow_config import get_roboflow_config
from roboflow import Roboflow

def test_actual_roboflow_output():
    """Test what the Roboflow model actually returns"""
    print("🔍 Testing Actual Roboflow Model Output")
    print("=" * 50)
    
    config = get_roboflow_config()
    
    try:
        # Initialize Roboflow
        rf = Roboflow(api_key=config['api_key'])
        workspace = rf.workspace()
        project = workspace.project(config['project_id'])
        model = project.version(config['model_version']).model
        
        # Find a test image
        test_images = [
            "../dataset/cattle/Gir/Gir_1.JPG",
            "../../dataset/cattle/Gir/Gir_1.JPG"
        ]
        
        test_image = None
        for img_path in test_images:
            if os.path.exists(img_path):
                test_image = img_path
                break
        
        if not test_image:
            # Create a dummy image
            from PIL import Image
            import numpy as np
            test_image = "test_cattle.jpg"
            dummy_img = Image.fromarray(np.random.randint(0, 255, (416, 416, 3), dtype=np.uint8))
            dummy_img.save(test_image)
            print(f"📷 Created dummy image: {test_image}")
        else:
            print(f"📷 Using test image: {test_image}")
        
        # Test different confidence levels
        confidence_levels = [10, 20, 30, 40, 50, 60, 70, 80, 90]
        
        for conf in confidence_levels:
            print(f"\n🧪 Testing confidence level: {conf}%")
            try:
                result = model.predict(test_image, confidence=conf, overlap=30)
                
                # Print raw result
                if hasattr(result, 'json'):
                    json_result = result.json()
                    print(f"   Raw JSON: {json_result}")
                    
                    if 'predictions' in json_result:
                        predictions = json_result['predictions']
                        print(f"   Predictions count: {len(predictions)}")
                        
                        for i, pred in enumerate(predictions):
                            print(f"   Prediction {i+1}:")
                            print(f"     Class: {pred.get('class', 'Unknown')}")
                            print(f"     Confidence: {pred.get('confidence', 0)}")
                            print(f"     Bbox: x={pred.get('x', 0)}, y={pred.get('y', 0)}, w={pred.get('width', 0)}, h={pred.get('height', 0)}")
                    else:
                        print("   No predictions in result")
                else:
                    print(f"   Result type: {type(result)}")
                    print(f"   Result: {result}")
                    
            except Exception as e:
                print(f"   Error at {conf}%: {e}")
        
        # Clean up dummy image
        if test_image == "test_cattle.jpg" and os.path.exists(test_image):
            os.remove(test_image)
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_actual_roboflow_output()