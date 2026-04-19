"""
Quick test to verify which model is being used
"""
import requests
import json

def test_model():
    """Test the model type and get a sample prediction"""
    
    # Check health
    print("🔍 Checking API health...")
    health = requests.get("http://127.0.0.1:8000/health")
    health_data = health.json()
    
    print(f"\n📊 Current Model Status:")
    print(f"   Model Type: {health_data.get('model_type', 'unknown')}")
    print(f"   Model Loaded: {health_data.get('model_loaded', False)}")
    print(f"   Supported Breeds: {health_data.get('supported_breeds', 0)}")
    
    if health_data.get('model_type') == 'roboflow':
        print("\n✅ SUCCESS: Using Roboflow trained model!")
        print("   This is the REAL trained model with 90.8% accuracy")
    elif health_data.get('model_type') == 'enhanced':
        print("\n⚠️  WARNING: Using Enhanced Classifier (rule-based fallback)")
        print("   This is NOT a trained model - predictions are based on simple rules")
    else:
        print(f"\n❌ Unknown model type: {health_data.get('model_type')}")
    
    # Get breeds
    print("\n📋 Available Breeds:")
    breeds = requests.get("http://127.0.0.1:8000/breeds")
    breeds_data = breeds.json()
    print(f"   Total: {breeds_data.get('total_count', 0)} breeds")
    print(f"   Cattle: {breeds_data.get('cattle_count', 0)}")
    print(f"   Buffalo: {breeds_data.get('buffalo_count', 0)}")

if __name__ == "__main__":
    try:
        test_model()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure the backend server is running!")
