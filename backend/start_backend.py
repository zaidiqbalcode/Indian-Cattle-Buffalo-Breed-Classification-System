#!/usr/bin/env python3
"""
Startup script for the cattle breed classifier backend.
This script ensures proper initialization and starts the server on localhost.
"""

import os
import sys
import uvicorn
from pathlib import Path

# Ensure we're in the backend directory
backend_dir = Path(__file__).parent
os.chdir(backend_dir)

# Add the backend directory to Python path
sys.path.insert(0, str(backend_dir))

# Create static directory if it doesn't exist
static_dir = backend_dir / "static"
static_dir.mkdir(exist_ok=True)

# Print startup information
print("🐄 Cattle Breed Classifier Backend")
print("=" * 40)
print(f"Backend directory: {backend_dir}")
print(f"Static directory: {static_dir}")
print(f"Python path: {sys.path[0]}")

if __name__ == "__main__":
    # Start the server on localhost (not 0.0.0.0) for better Windows compatibility
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",  # Use localhost instead of 0.0.0.0
        port=8000,
        reload=True,
        log_level="info"
    )