"""
Use Roboflow Inference API directly for better results
"""
from roboflow import Roboflow
import os

def test_inference_api():
    """Test using direct inference API"""
    
    api_key = "kfiyeXmnNC7j14jEOdzD"
    
    print("🔍 Testing Roboflow Inference API")
    print("=" * 50)
    
    # Initialize
    rf = Roboflow(api_key=api_key)
    
    # Try to list projects
    workspace = rf.workspace()
    print(f"\n📊 Workspace: {workspace}")
    
    # Check if we need to use the full project path
    try:
        # Method 1: Try the full project ID
        project = workspace.project("cattle-buffalo-breeds-q5sgq-79kyd")
        print(f"✅ Project loaded: {project}")
        
        version = project.version(1)
        print(f"✅ Version loaded: {version}")
        
        model = version.model
        print(f"✅ Model: {model}")
        print(f"   Model type: {type(model)}")
        
        # Test prediction
        test_image = "dataset/cattle/Gir/Gir_1.JPG"
        if os.path.exists(test_image):
            print(f"\n📷 Testing with: {test_image}")
            
            result = model.predict(test_image, hosted=True)
            print(f"\n📊 Result: {result}")
            
            if hasattr(result, 'json'):
                result_json = result.json()
                print(f"📊 JSON: {result_json}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_inference_api()
