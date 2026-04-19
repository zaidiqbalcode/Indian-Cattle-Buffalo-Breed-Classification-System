"""Direct test of Roboflow model"""
from roboflow import Roboflow
import os

api_key = "kfiyeXmnNC7j14jEOdzD"
project_id = "cattle-buffalo-breeds-q5sgq-79kyd"

print("Testing Roboflow Model Direct Access")
print("=" * 50)

rf = Roboflow(api_key=api_key)
workspace = rf.workspace()
project = workspace.project(project_id)
version = project.version(1)
model = version.model

print(f"Model Type: {type(model)}")
print(f"Model Info: {model}")

# Test with a clear cattle image
test_image = "dataset/cattle/Jersey/Jersey_1.JPG"
if not os.path.exists(test_image):
    # Try finding any cattle image
    for breed_dir in ["Gir", "Sahiwal", "Jersey", "Hariana"]:
        path = f"dataset/cattle/{breed_dir}"
        if os.path.exists(path):
            files = [f for f in os.listdir(path) if f.endswith(('.jpg', '.JPG', '.jpeg'))]
            if files:
                test_image = os.path.join(path, files[0])
                break

print(f"\nTesting with: {test_image}")

try:
    result = model.predict(test_image, hosted=False)
    print(f"\nResult Type: {type(result)}")
    print(f"\nResult: {result}")
    
    if hasattr(result, 'json'):
        data = result.json()
        print(f"\n{'='*60}")
        print("FULL JSON OUTPUT:")
        print(f"{'='*60}")
        import json
        print(json.dumps(data, indent=2))
        print(f"{'='*60}")
        
        # Check for predictions array (from detection model)
        if 'predictions' in data:
            preds = data['predictions']
            print(f"\n📊 Predictions Array: {len(preds)} detections")
            if preds and len(preds) > 0:
                print(f"\n✅ DETECTIONS FOUND:")
                for i, pred in enumerate(preds[:5]):
                    print(f"\n  Detection #{i+1}:")
                    breed = pred.get('class', pred.get('top', pred.get('predicted_class', 'Unknown')))
                    conf = pred.get('confidence', 0)
                    print(f"    Breed: {breed}")
                    print(f"    Confidence: {conf:.1%}")
                    if 'x' in pred and 'y' in pred:
                        print(f"    Location: ({pred['x']}, {pred['y']})")
            else:
                print(f"\n⚠️ Empty predictions array - no cattle detected in image")
        
        # Check for top-level classification (from single-label model)
        if 'top' in data:
            print(f"\n🎯 TOP CLASSIFICATION:")
            print(f"   Breed: {data['top']}")
            print(f"   Confidence: {data.get('confidence', 0):.1%}")
            
        # Check for predicted_classes (multi-label)
        if 'predicted_classes' in data:
            print(f"\n🏷️ PREDICTED CLASSES: {data['predicted_classes']}")
            
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
