"""
Debug Roboflow model to understand what type it is and how to use it
"""
import sys
import os

model_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'model'))
sys.path.insert(0, model_dir)

from roboflow import Roboflow
from roboflow_config import get_roboflow_config

def debug_roboflow_model():
    """Debug the Roboflow model setup"""
    
    print("🔍 Debugging Roboflow Model Configuration")
    print("=" * 50)
    
    config = get_roboflow_config()
    
    # Initialize Roboflow
    rf = Roboflow(api_key=config['api_key'])
    
    print("\n📊 Workspace Info:")
    workspace = rf.workspace()
    print(f"   Workspace: {workspace}")
    
    print("\n📊 Project Info:")
    project = workspace.project(config['project_id'])
    print(f"   Project: {project}")
    print(f"   Project Name: {config['project_id']}")
    
    print("\n📊 Model Version Info:")
    try:
        version = project.version(config['model_version'])
        print(f"   Version: {version}")
        print(f"   Model type: {getattr(version, 'type', 'unknown')}")
        
        # Get model
        model = version.model
        print(f"\n📊 Model Details:")
        print(f"   Model object: {model}")
        print(f"   Model type: {type(model)}")
        
        # Try to get model info
        if hasattr(model, 'model_type'):
            print(f"   Model Type: {model.model_type}")
        if hasattr(model, 'model_format'):
            print(f"   Model Format: {model.model_format}")
            
        print("\n💡 Recommendation:")
        print("   If this is a classification model, use: model.predict()")
        print("   If this is an object detection model, it needs clear cattle in frame")
        
        # Try a test prediction with a better image
        print("\n🧪 Testing with different confidence thresholds:")
        test_image = "dataset/cattle/Gir/Gir_1.JPG"
        if os.path.exists(test_image):
            for conf in [1, 5, 10, 20, 40]:
                try:
                    result = model.predict(test_image, confidence=conf, overlap=50)
                    result_data = result.json() if hasattr(result, 'json') else result
                    pred_count = len(result_data.get('predictions', []))
                    print(f"   Confidence {conf}%: {pred_count} detections")
                    if pred_count > 0:
                        for p in result_data['predictions'][:3]:
                            print(f"      - {p.get('class', 'unknown')}: {p.get('confidence', 0):.2%}")
                except Exception as e:
                    print(f"   Confidence {conf}%: Error - {e}")
        
    except Exception as e:
        print(f"   Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_roboflow_model()
