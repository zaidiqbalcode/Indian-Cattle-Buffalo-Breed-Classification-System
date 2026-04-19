"""
Get class names mapping from Roboflow
"""
import sys
import os

model_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'model'))
sys.path.insert(0, model_dir)

from roboflow import Roboflow
from roboflow_config import get_roboflow_config

def get_class_mapping():
    """Get the class ID to breed name mapping"""
    
    config = get_roboflow_config()
    rf = Roboflow(api_key=config['api_key'])
    
    workspace = rf.workspace()
    project = workspace.project(config['project_id'])
    version = project.version(config['model_version'])
    
    print("🔍 Fetching Dataset Info...")
    
    # Download dataset to get class names
    try:
        dataset = version.download("yolov8")
        print(f"\n✅ Dataset downloaded to: {dataset.location}")
        
        # Read data.yaml to get class names
        import yaml
        data_yaml_path = os.path.join(dataset.location, "data.yaml")
        
        if os.path.exists(data_yaml_path):
            with open(data_yaml_path, 'r') as f:
                data = yaml.safe_load(f)
                
            print("\n📋 Class Mapping:")
            if 'names' in data:
                for class_id, class_name in data['names'].items():
                    print(f"   {class_id}: {class_name}")
                
                # Save mapping
                import json
                mapping_file = "model/roboflow_class_mapping.json"
                with open(mapping_file, 'w') as f:
                    json.dump(data['names'], f, indent=2)
                
                print(f"\n✅ Saved mapping to: {mapping_file}")
                return data['names']
                
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    return None

if __name__ == "__main__":
    get_class_mapping()
