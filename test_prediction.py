#!/usr/bin/env python3
"""
Test the prediction endpoint with a sample image
"""
import requests
import os

# Find a test image
test_images = [
    "C:/projects/capston-project/dataset/cattle/Gir/Gir_1.JPG",
    "C:/projects/capston-project/dataset/cattle/Sahiwal/Sahiwal_1.JPG",
    "C:/projects/capston-project/dataset/archive (2)/Indian_bovine_breeds/Indian_bovine_breeds/Gir/Gir_1.JPG"
]

test_image = None
for img_path in test_images:
    if os.path.exists(img_path):
        test_image = img_path
        break

if not test_image:
    print("❌ No test image found")
    exit(1)

print(f"📷 Testing with: {test_image}")

try:
    # Test prediction endpoint
    with open(test_image, 'rb') as f:
        files = {'file': f}
        response = requests.post(
            'http://localhost:8000/predict',
            files=files,
            params={'top_k': 3, 'confidence_threshold': 0.1}
        )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Prediction successful!")
        print(f"📊 Top prediction: {result['top_prediction']['breed']} ({result['top_prediction']['confidence']:.1%})")
        print(f"⏱️ Processing time: {result['processing_time']:.2f}s")
        
        print("\n🐄 All predictions:")
        for pred in result['predictions']:
            print(f"   {pred['rank']}. {pred['breed']}: {pred['confidence']:.1%}")
    else:
        print(f"❌ Prediction failed: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"❌ Error: {e}")