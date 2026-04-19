#!/usr/bin/env bash
# Frontend development server launcher
# Run this to start the React development server

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "✗ Node.js is not installed. Please install Node.js first."
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "✗ npm is not installed. Please install npm first."
    exit 1
fi

echo "✓ Node.js and npm found"

# Check if we're in the right directory
if [ ! -f "package.json" ]; then
    echo "Error: Please run this script from the frontend directory"
    echo "Usage: cd frontend && ./start_frontend.sh"
    exit 1
fi

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
    if [ $? -ne 0 ]; then
        echo "✗ Failed to install dependencies"
        exit 1
    fi
    echo "✓ Dependencies installed"
fi

# Set environment variables
export REACT_APP_API_URL=http://localhost:8000

echo "Starting React development server..."
echo "Frontend will be available at: http://localhost:3000"
echo "Make sure the backend is running at: http://localhost:8000"

# Start the development server
npm start