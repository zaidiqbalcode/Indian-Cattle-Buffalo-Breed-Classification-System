#!/usr/bin/env python3
"""
Simple test to debug the health endpoint issue.
"""
import sys
import os

# Add the backend directory to Python path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

# Add model directory to path
model_dir = os.path.abspath(os.path.join(backend_dir, '../model'))
sys.path.insert(0, model_dir)

try:
    print("Testing ML service...")
    from app.services.ml_service import get_ml_service, initialize_ml_service
    
    # Initialize the service
    print("Initializing ML service...")
    initialize_ml_service(model_path=None, class_mapping_path=None, roboflow_api_key=None)
    
    print("Getting ML service...")
    ml_service = get_ml_service()
    
    print(f"Model loaded: {ml_service.is_model_loaded()}")
    print(f"Model type: {ml_service.model_type}")
    print(f"Supported breeds: {len(ml_service.get_supported_breeds())}")
    
    print("✅ ML service test passed!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()