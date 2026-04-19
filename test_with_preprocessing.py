"""
Test with proper image preprocessing
"""
import sys
import os
from PIL import Image

model_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'model'))
sys.path.insert(0, model_dir)

from working_roboflow import WorkingRoboflowClassifier
from roboflow_config import get_roboflow_config

def test_with_preprocessing():
    """Test Roboflow with proper image preprocessing"""
    
    print("🧪 Testing Roboflow with Image Preprocessing")
    print("=" * 50)
    
    config = get_roboflow_config()
    
    # Create classifier
    classifier = WorkingRoboflowClassifier(
        api_key=config['api_key'],
        project_id=config['project_id'],
        model_version=config['model_version']
    )
    
    # Setup
    if not classifier.setup():
        print("❌ Setup failed!")
        return
    
    # Find test image
    test_images = [
        "dataset/cattle/Gir/Gir_1.JPG",
        "dataset/cattle/Sahiwal",
        "dataset/cattle/Jersey",
    ]
    
    original_image = None
    for path in test_images:
        if os.path.isfile(path):
            original_image = path
            break
        elif os.path.isdir(path):
            files = [f for f in os.listdir(path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if files:
                original_image = os.path.join(path, files[0])
                break
    
    if not original_image:
        print("❌ No test image found")
        return
    
    print(f"📷 Original image: {original_image}")
    
    # Preprocess image - resize and convert
    try:
        img = Image.open(original_image)
        print(f"   Original size: {img.size}")
        print(f"   Original mode: {img.mode}")
        
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize to at least 640x640 as per model preprocessing
        target_size = (640, 640)
        img_resized = img.resize(target_size, Image.Resampling.LANCZOS)
        
        # Save preprocessed image
        preprocessed_path = "test_preprocessed.jpg"
        img_resized.save(preprocessed_path, "JPEG", quality=95)
        
        print(f"✅ Preprocessed image saved: {preprocessed_path}")
        print(f"   New size: {img_resized.size}")
        
        # Test with preprocessed image
        print(f"\n🔍 Testing with preprocessed image...")
        result = classifier.predict_breed(preprocessed_path, confidence_threshold=0.01)
        
        print(f"\n📊 Result:")
        print(f"   Success: {result.get('success', False)}")
        
        if result.get('success'):
            predictions = result.get('predictions', [])
            print(f"   Predictions: {len(predictions)}")
            
            if predictions:
                print(f"\n✅ REAL Roboflow Predictions:")
                for i, pred in enumerate(predictions[:5]):
                    print(f"      {i+1}. {pred['breed']}: {pred['confidence']:.1%}")
            else:
                print(f"\n⚠️  No predictions returned")
        else:
            print(f"   Error: {result.get('error', 'Unknown')}")
        
        # Clean up
        if os.path.exists(preprocessed_path):
            os.remove(preprocessed_path)
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_with_preprocessing()
