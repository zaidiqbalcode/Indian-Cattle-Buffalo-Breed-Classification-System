"""
Test Roboflow Integration
This script tests the Roboflow pretrained model integration
"""

import os
import sys
import time
from PIL import Image
import requests

# Add model directory to path
model_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, model_dir)

from roboflow_config import get_roboflow_config, validate_config
from roboflow_model import create_roboflow_classifier

def test_configuration():
    """Test Roboflow configuration."""
    print("🔧 Testing Roboflow Configuration...")
    print("=" * 50)
    
    config = get_roboflow_config()
    valid, issues = validate_config()
    
    print(f"📋 Configuration:")
    print(f"   API Key: {'✅ Set' if config['api_key'] != 'your_roboflow_api_key_here' else '❌ Not set'}")
    print(f"   Project: {config['project_id']}")
    print(f"   Version: {config['model_version']}")
    print(f"   Expected Accuracy: {config['expected_accuracy']}%")
    
    if valid:
        print("\n✅ Configuration is valid!")
        return True
    else:
        print("\n❌ Configuration issues:")
        for issue in issues:
            print(f"   {issue}")
        return False

def test_model_loading():
    """Test model loading."""
    print("\n🤖 Testing Model Loading...")
    print("=" * 50)
    
    config = get_roboflow_config()
    
    try:
        # Create classifier
        print("Creating classifier...")
        classifier = create_roboflow_classifier(config['api_key'])
        
        # Check model info
        if hasattr(classifier, 'get_model_info'):
            info = classifier.get_model_info()
            print(f"📊 Model Info:")
            print(f"   Type: {info.get('model_type', 'Unknown')}")
            print(f"   Status: {info.get('status', 'Unknown')}")
            print(f"   Version: {info.get('version', 'Unknown')}")
            print(f"   Accuracy: {info.get('accuracy', 'Unknown')}")
            return True
        else:
            print("⚠️  Using mock classifier")
            return False
            
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return False

def test_sample_prediction():
    """Test prediction with sample image."""
    print("\n🐄 Testing Sample Prediction...")
    print("=" * 50)
    
    config = get_roboflow_config()
    
    try:
        # Create classifier
        classifier = create_roboflow_classifier(config['api_key'])
        
        # Create a sample image for testing
        sample_image_path = "test_sample.jpg"
        
        # Try to find a cattle image in dataset
        dataset_paths = [
            "../dataset/cattle/Gir",
            "../dataset/cattle/Sahiwal", 
            "../dataset/cattle/Jersey",
            "../../dataset/cattle/Gir",
            "../../dataset/cattle/Sahiwal"
        ]
        
        sample_found = False
        for dataset_path in dataset_paths:
            if os.path.exists(dataset_path):
                files = os.listdir(dataset_path)
                image_files = [f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
                if image_files:
                    sample_image_path = os.path.join(dataset_path, image_files[0])
                    sample_found = True
                    print(f"📷 Using sample image: {sample_image_path}")
                    break
        
        if not sample_found:
            # Create a dummy image for testing
            print("📷 Creating dummy test image...")
            from PIL import Image
            import numpy as np
            
            # Create a random image
            dummy_image = Image.fromarray(np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8))
            dummy_image.save(sample_image_path)
            print(f"📷 Created dummy image: {sample_image_path}")
        
        # Make prediction
        print("🔮 Making prediction...")
        start_time = time.time()
        
        result = classifier.predict_breed(sample_image_path)
        
        prediction_time = time.time() - start_time
        
        print(f"⏱️  Prediction time: {prediction_time:.2f}s")
        
        if result.get('success'):
            print("✅ Prediction successful!")
            if result.get('predictions'):
                print("📊 Top predictions:")
                for i, pred in enumerate(result['predictions'][:3]):
                    print(f"   {i+1}. {pred['breed']}: {pred['confidence']:.3f}")
            else:
                print("⚠️  No predictions returned")
        else:
            print(f"❌ Prediction failed: {result.get('error', 'Unknown error')}")
        
        # Clean up dummy image
        if not sample_found and os.path.exists(sample_image_path):
            os.remove(sample_image_path)
        
        return result.get('success', False)
        
    except Exception as e:
        print(f"❌ Error during prediction: {e}")
        return False

def test_backend_integration():
    """Test backend API integration."""
    print("\n🌐 Testing Backend Integration...")
    print("=" * 50)
    
    # Check if backend is running
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print("✅ Backend is running!")
            print(f"   Status: {health_data.get('status', 'Unknown')}")
            print(f"   Model Loaded: {health_data.get('model_loaded', False)}")
            print(f"   Version: {health_data.get('version', 'Unknown')}")
            return True
        else:
            print(f"❌ Backend unhealthy: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Backend not accessible: {e}")
        print("💡 Start backend with: python start_backend.py")
        return False

def main():
    """Run all tests."""
    print("🧪 Roboflow Integration Test Suite")
    print("=" * 60)
    
    tests = [
        ("Configuration", test_configuration),
        ("Model Loading", test_model_loading), 
        ("Sample Prediction", test_sample_prediction),
        ("Backend Integration", test_backend_integration)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ Test '{test_name}' failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n📋 Test Results Summary")
    print("=" * 60)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"   {test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your Roboflow integration is working perfectly!")
    else:
        print("⚠️  Some tests failed. Check the setup guide in ROBOFLOW_SETUP.md")
        
        if not results.get("Configuration"):
            print("💡 First, fix your Roboflow API key configuration")
        elif not results.get("Backend Integration"):
            print("💡 Make sure to start the backend server")

if __name__ == "__main__":
    main()