#!/usr/bin/env python3
"""
Backend server launcher
Run this to start the FastAPI backend server
"""

import os
import sys
import subprocess
import argparse

def check_dependencies():
    """Check if required packages are installed."""
    try:
        import fastapi
        import uvicorn
        import torch
        print("✓ FastAPI and dependencies found")
        return True
    except ImportError as e:
        print(f"✗ Missing dependencies: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        return False

def check_model_files():
    """Check if model files exist."""
    model_path = "../model/saved_models/best_model.pth"
    mapping_path = "../model/saved_models/class_mapping.json"
    
    if not os.path.exists(model_path):
        print(f"✗ Model file not found: {model_path}")
        print("Please train the model first or update the MODEL_PATH environment variable")
        return False
    
    if not os.path.exists(mapping_path):
        print(f"✗ Class mapping file not found: {mapping_path}")
        print("Please train the model first or update the CLASS_MAPPING_PATH environment variable")
        return False
    
    print("✓ Model files found")
    return True

def main():
    parser = argparse.ArgumentParser(description='Start FastAPI backend server')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--port', default=8000, type=int, help='Port to bind to')
    parser.add_argument('--reload', action='store_true', help='Enable auto-reload')
    args = parser.parse_args()
    
    # Check if we're in the right directory
    if not os.path.exists('app'):
        print("Error: Please run this script from the backend directory")
        print("Usage: cd backend && python start_server.py")
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check model files (optional - server will still start but predictions will fail)
    model_available = check_model_files()
    if not model_available:
        print("⚠ Warning: Model files not found. Server will start but predictions will fail.")
        print("Train the model first for full functionality.")
    
    # Build command
    cmd = [
        sys.executable, '-m', 'uvicorn',
        'app.main:app',
        '--host', args.host,
        '--port', str(args.port)
    ]
    
    if args.reload:
        cmd.append('--reload')
    
    print(f"Starting server on http://{args.host}:{args.port}")
    print(f"API documentation: http://{args.host}:{args.port}/docs")
    print(f"Command: {' '.join(cmd)}")
    
    # Set environment variables if not set
    if not os.getenv('MODEL_PATH'):
        os.environ['MODEL_PATH'] = "../model/saved_models/best_model.pth"
    if not os.getenv('CLASS_MAPPING_PATH'):
        os.environ['CLASS_MAPPING_PATH'] = "../model/saved_models/class_mapping.json"
    
    # Run server
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Server failed with exit code {e.returncode}")
        sys.exit(e.returncode)
    except KeyboardInterrupt:
        print("\nServer stopped by user")
        sys.exit(0)

if __name__ == "__main__":
    main()