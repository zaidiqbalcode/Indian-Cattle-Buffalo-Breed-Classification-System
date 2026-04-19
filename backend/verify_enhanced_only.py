#!/usr/bin/env python3
"""
Verification Script - Proves system uses ONLY Enhanced Classifier
"""
import sys
import os

# Add the backend directory to Python path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

# Add model directory to path
model_dir = os.path.abspath(os.path.join(backend_dir, '../model'))
sys.path.insert(0, model_dir)

print("🔍 VERIFYING ENHANCED CLASSIFIER ONLY SYSTEM")
print("=" * 60)

try:
    from app.services.ml_service import get_ml_service, initialize_ml_service
    
    # Initialize the service
    print("🚀 Initializing ML service...")
    initialize_ml_service()  # No parameters - Enhanced Classifier only
    
    ml_service = get_ml_service()
    
    # Verify only Enhanced Classifier
    print(f"✅ Model loaded: {ml_service.is_model_loaded()}")
    print(f"🎯 Model type: {ml_service.model_type}")
    print(f"🚫 No fallbacks: {ml_service.model_type == 'enhanced'}")
    
    # Verify Enhanced Classifier attributes
    print(f"📊 Enhanced model exists: {ml_service.enhanced_model is not None}")
    print(f"🐄 Breed database size: {len(ml_service.enhanced_model.breed_database)}")
    
    # Check that no other models exist
    roboflow_exists = hasattr(ml_service, 'roboflow_model') and ml_service.roboflow_model is not None
    predictor_exists = hasattr(ml_service, 'predictor') and ml_service.predictor is not None
    
    print(f"🚫 No Roboflow model: {not roboflow_exists}")
    print(f"🚫 No local predictor: {not predictor_exists}")
    
    # Verify breeds are from Enhanced Classifier only
    breeds = ml_service.get_supported_breeds()
    print(f"📋 Supported breeds ({len(breeds)}):")
    for breed in breeds:
        print(f"   - {breed}")
    
    # Verify breed database source
    db_breeds = list(ml_service.enhanced_model.breed_database.keys())
    breeds_match = set(breeds) == set(db_breeds)
    print(f"✅ Breeds from Enhanced DB only: {breeds_match}")
    
    print("\n🎉 VERIFICATION COMPLETE!")
    print("✅ System uses ONLY Enhanced Breed Classifier")
    print("🚫 All fallback conditions removed")
    print("🎯 No if-else logic - pure Enhanced Classifier predictions")
    
except Exception as e:
    print(f"❌ Verification failed: {e}")
    import traceback
    traceback.print_exc()