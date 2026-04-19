"""
Roboflow Configuration
Set your Roboflow API key and project settings here
"""

# Roboflow API Configuration
ROBOFLOW_CONFIG = {
    # Get your API key from https://app.roboflow.com/settings/api
    "api_key": "kfiyeXmnNC7j14jEOdzD",  # Replace with your actual API key
    
    # Project configuration (CORRECT MODEL)
    "project_id": "cattle-buffalo-breeds-q5sgq-79kyd",  # Your actual project name
    "model_version": 1,  # Model version to use
    
    # Prediction settings
    "confidence_threshold": 0.5,  # Minimum confidence for predictions
    "overlap_threshold": 0.5,     # For object detection (if applicable)
    
    # Model info (from your screenshot)
    "expected_accuracy": 90.8,    # Expected validation accuracy
    "model_type": "YOLOv8",      # Model architecture
    "dataset_size": "large",      # Dataset characteristics
}

# Environment variable names (alternative to hardcoding)
ENV_VARS = {
    "api_key": "ROBOFLOW_API_KEY",
    "project_id": "ROBOFLOW_PROJECT_ID", 
    "model_version": "ROBOFLOW_MODEL_VERSION"
}

def get_roboflow_config():
    """Get Roboflow configuration with environment variable fallback."""
    import os
    
    config = ROBOFLOW_CONFIG.copy()
    
    # Override with environment variables if available
    if os.getenv(ENV_VARS["api_key"]):
        config["api_key"] = os.getenv(ENV_VARS["api_key"])
    
    if os.getenv(ENV_VARS["project_id"]):
        config["project_id"] = os.getenv(ENV_VARS["project_id"])
    
    if os.getenv(ENV_VARS["model_version"]):
        try:
            config["model_version"] = int(os.getenv(ENV_VARS["model_version"]))
        except ValueError:
            pass
    
    return config

def validate_config():
    """Validate Roboflow configuration."""
    config = get_roboflow_config()
    
    issues = []
    
    if not config["api_key"] or config["api_key"] == "your_roboflow_api_key_here":
        issues.append("❌ Roboflow API key not set")
    
    if not config["project_id"]:
        issues.append("❌ Project ID not set")
    
    if config["model_version"] < 1:
        issues.append("❌ Invalid model version")
    
    return len(issues) == 0, issues

if __name__ == "__main__":
    print("🐄 Roboflow Configuration Check")
    print("=" * 40)
    
    config = get_roboflow_config()
    valid, issues = validate_config()
    
    print(f"📋 Configuration:")
    print(f"   API Key: {'✅ Set' if config['api_key'] != 'your_roboflow_api_key_here' else '❌ Not set'}")
    print(f"   Project: {config['project_id']}")
    print(f"   Version: {config['model_version']}")
    print(f"   Expected Accuracy: {config['expected_accuracy']}%")
    
    if valid:
        print("\n✅ Configuration is valid!")
    else:
        print("\n❌ Configuration issues:")
        for issue in issues:
            print(f"   {issue}")
        
        print("\n💡 To fix:")
        print("   1. Get API key from: https://app.roboflow.com/settings/api")
        print("   2. Update ROBOFLOW_CONFIG in this file")
        print("   3. Or set environment variables:")
        print(f"      - {ENV_VARS['api_key']}")
        print(f"      - {ENV_VARS['project_id']}")
        print(f"      - {ENV_VARS['model_version']}")