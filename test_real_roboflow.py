"""
Test script to verify Roboflow API is being called correctly
"""
import sys
import os

# Add model directory to path
model_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'model'))
sys.path.insert(0, model_dir)

from working_roboflow import WorkingRoboflowClassifier
from roboflow_config import get_roboflow_config

def test_roboflow_direct():
    """Test Roboflow API directly"""
    
    print("🧪 Testing Roboflow API Direct Call")
    print("=" * 50)
    
    # Get config
    config = get_roboflow_config()
    print(f"📋 Config: Project={config['project_id']}, Version={config['model_version']}")
    
    # Create classifier
    classifier = WorkingRoboflowClassifier(
        api_key=config['api_key'],
        project_id=config['project_id'],
        model_version=config['model_version']
    )
    
    # Setup
    print("\n🔄 Setting up Roboflow model...")
    if not classifier.setup():
        print("❌ Setup failed!")
        return
    
    # Find a test image
    test_image = None
    possible_paths = [
        "dataset/cattle/Gir",
        "dataset/cattle/Sahiwal",
        "dataset/cattle/Jersey",
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            files = [f for f in os.listdir(path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if files:
                test_image = os.path.join(path, files[0])
                break
    
    if not test_image:
        print("❌ No test image found in dataset")
        print("💡 Please ensure dataset folder exists with cattle images")
        return
    
    print(f"\n📷 Testing with image: {test_image}")
    
    # Make prediction with low threshold to see what Roboflow returns
    print("\n🔍 Calling Roboflow API...")
    result = classifier.predict_breed(test_image, confidence_threshold=0.1)
    
    print(f"\n📊 Result:")
    print(f"   Success: {result.get('success', False)}")
    
    if result.get('success'):
        predictions = result.get('predictions', [])
        print(f"   Predictions: {len(predictions)}")
        
        if predictions:
            print(f"\n✅ Real Roboflow Predictions:")
            for i, pred in enumerate(predictions[:5]):
                print(f"      {i+1}. {pred['breed']}: {pred['confidence']:.1%}")
        else:
            print(f"\n⚠️  No predictions returned (model didn't detect anything)")
            print(f"   This is CORRECT behavior - means trained model found no cattle/buffalo")
    else:
        print(f"   Error: {result.get('error', 'Unknown')}")
    
    print(f"\n📄 Full result: {result}")

if __name__ == "__main__":
    try:
        test_roboflow_direct()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
