import React, { useState } from 'react';
import ImageUploader from '../components/ImageUploader';
import ResultCard from '../components/ResultCard';
import { breedAPI, handleAPIError } from '../services/api';
import { Settings, HelpCircle } from 'lucide-react';

const HomePage = () => {
  const [selectedImage, setSelectedImage] = useState(null);
  const [result, setResult] = useState(null);
  const [breedInfo, setBreedInfo] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showSettings, setShowSettings] = useState(false);
  
  // Prediction settings
  const [settings, setSettings] = useState({
    topK: 3,
    confidenceThreshold: 0.1
  });

  const handleImageSelect = (file) => {
    setSelectedImage(file);
    setResult(null);
    setBreedInfo(null);
    setError(null);
    
    if (file) {
      handlePredict(file);
    }
  };

  const handlePredict = async (file) => {
    try {
      setLoading(true);
      setError(null);
      
      // Make prediction
      const predictionResult = await breedAPI.predictBreed(file, {
        topK: settings.topK,
        confidenceThreshold: settings.confidenceThreshold
      });
      
      setResult(predictionResult);
      
      // Fetch breed information for the top prediction
      try {
        const breedInfoResult = await breedAPI.getBreedInfo(predictionResult.top_prediction.breed);
        setBreedInfo(breedInfoResult);
      } catch (breedError) {
        console.warn('Could not fetch breed info:', breedError);
        // Don't fail the whole process if breed info fails
      }
      
    } catch (err) {
      const errorInfo = handleAPIError(err);
      setError(errorInfo.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRetry = () => {
    if (selectedImage) {
      handlePredict(selectedImage);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div>
              <h1 className="text-xl font-semibold text-gray-900">Breed Classifier</h1>
              <p className="text-sm text-gray-600">Indian Cattle & Buffalo Recognition</p>
            </div>
            
            <div className="flex items-center space-x-2">
              <button
                onClick={() => setShowSettings(!showSettings)}
                className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100"
                title="Settings"
              >
                <Settings className="w-5 h-5" />
              </button>
              
              <button
                className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100"
                title="Help"
              >
                <HelpCircle className="w-5 h-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Settings Panel */}
      {showSettings && (
        <div className="bg-blue-50 border-b border-blue-200">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <h3 className="font-medium text-gray-900 mb-3">Prediction Settings</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Top Predictions ({settings.topK})
                </label>
                <input
                  type="range"
                  min="1"
                  max="10"
                  value={settings.topK}
                  onChange={(e) => setSettings({...settings, topK: parseInt(e.target.value)})}
                  className="w-full"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>1</span>
                  <span>10</span>
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Confidence Threshold ({(settings.confidenceThreshold * 100).toFixed(0)}%)
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={settings.confidenceThreshold}
                  onChange={(e) => setSettings({...settings, confidenceThreshold: parseFloat(e.target.value)})}
                  className="w-full"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>0%</span>
                  <span>100%</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left Column - Upload */}
          <div>
            <div className="mb-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Upload Image</h2>
              <p className="text-gray-600">
                Upload a photo of cattle or buffalo to identify the breed using AI
              </p>
            </div>
            
            <ImageUploader
              onImageSelect={handleImageSelect}
              loading={loading}
              error={error}
            />
            
            {error && (
              <div className="mt-4 text-center">
                <button
                  onClick={handleRetry}
                  className="btn-primary"
                  disabled={!selectedImage}
                >
                  Try Again
                </button>
              </div>
            )}
          </div>

          {/* Right Column - Results */}
          <div>
            <div className="mb-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Results</h2>
              <p className="text-gray-600">
                AI-powered breed classification with confidence scores
              </p>
            </div>
            
            <ResultCard
              result={result}
              breedInfo={breedInfo}
              loading={loading}
            />
          </div>
        </div>

        {/* Tips Section */}
        {!result && !loading && (
          <div className="mt-12 bg-white rounded-lg border border-gray-200 p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Tips for Better Results</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-gray-600">
              <div>
                <h4 className="font-medium text-gray-900 mb-2">Image Quality</h4>
                <ul className="space-y-1">
                  <li>• Use clear, well-lit photos</li>
                  <li>• Ensure the animal is the main subject</li>
                  <li>• Avoid blurry or distant shots</li>
                </ul>
              </div>
              <div>
                <h4 className="font-medium text-gray-900 mb-2">Best Angles</h4>
                <ul className="space-y-1">
                  <li>• Side profile views work best</li>
                  <li>• Include head and body features</li>
                  <li>• Minimize background distractions</li>
                </ul>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default HomePage;