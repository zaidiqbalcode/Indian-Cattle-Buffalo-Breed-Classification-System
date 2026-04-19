import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Camera, Upload, X, FileImage, AlertCircle } from 'lucide-react';

const ImageUploader = ({ onImageSelect, loading, error }) => {
  const [preview, setPreview] = useState(null);
  const [dragActive, setDragActive] = useState(false);

  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    if (rejectedFiles.length > 0) {
      console.error('File rejected:', rejectedFiles[0].errors);
      return;
    }

    const file = acceptedFiles[0];
    if (file) {
      // Create preview
      const previewUrl = URL.createObjectURL(file);
      setPreview(previewUrl);
      
      // Notify parent component
      onImageSelect(file);
    }
  }, [onImageSelect]);

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.bmp', '.tiff']
    },
    multiple: false,
    maxSize: 10 * 1024 * 1024, // 10MB
    onDragEnter: () => setDragActive(true),
    onDragLeave: () => setDragActive(false),
  });

  const clearPreview = () => {
    if (preview) {
      URL.revokeObjectURL(preview);
      setPreview(null);
    }
    onImageSelect(null);
  };

  const handleCameraCapture = (event) => {
    const file = event.target.files[0];
    if (file) {
      const previewUrl = URL.createObjectURL(file);
      setPreview(previewUrl);
      onImageSelect(file);
    }
  };

  return (
    <div className="w-full">
      {/* Upload Area */}
      {!preview && (
        <div
          {...getRootProps()}
          className={`
            relative border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors duration-200
            ${isDragActive && !isDragReject ? 'border-primary-400 bg-primary-50' : ''}
            ${isDragReject ? 'border-red-400 bg-red-50' : ''}
            ${!isDragActive && !isDragReject ? 'border-gray-300 hover:border-primary-400 hover:bg-gray-50' : ''}
            ${loading ? 'pointer-events-none opacity-50' : ''}
          `}
        >
          <input {...getInputProps()} />
          
          <div className="flex flex-col items-center space-y-4">
            <div className="flex items-center justify-center w-16 h-16 bg-primary-100 rounded-full">
              <Upload className="w-8 h-8 text-primary-600" />
            </div>
            
            <div>
              <p className="text-lg font-medium text-gray-900">
                {isDragActive ? (
                  isDragReject ? 'File type not supported' : 'Drop image here'
                ) : (
                  'Drag & drop an image here'
                )}
              </p>
              <p className="text-sm text-gray-500 mt-1">
                or click to select a file
              </p>
            </div>
            
            <div className="text-xs text-gray-400">
              Supports: JPG, PNG, BMP, TIFF (max 10MB)
            </div>
          </div>
          
          {/* Loading overlay */}
          {loading && (
            <div className="absolute inset-0 flex items-center justify-center bg-white bg-opacity-75 rounded-lg">
              <div className="spinner"></div>
            </div>
          )}
        </div>
      )}

      {/* Camera Input */}
      {!preview && (
        <div className="mt-4 text-center">
          <label className="inline-flex items-center px-4 py-2 bg-green-600 hover:bg-green-700 text-white font-medium rounded-lg cursor-pointer transition-colors duration-200">
            <Camera className="w-4 h-4 mr-2" />
            Take Photo
            <input
              type="file"
              accept="image/*"
              capture="environment"
              className="hidden"
              onChange={handleCameraCapture}
              disabled={loading}
            />
          </label>
        </div>
      )}

      {/* Preview */}
      {preview && (
        <div className="relative">
          <div className="relative bg-gray-100 rounded-lg overflow-hidden">
            <img
              src={preview}
              alt="Preview"
              className="w-full h-64 object-contain"
            />
            
            {/* Remove button */}
            <button
              onClick={clearPreview}
              className="absolute top-2 right-2 p-1 bg-red-500 hover:bg-red-600 text-white rounded-full transition-colors duration-200"
              disabled={loading}
            >
              <X className="w-4 h-4" />
            </button>
            
            {/* Loading overlay */}
            {loading && (
              <div className="absolute inset-0 flex items-center justify-center bg-black bg-opacity-50 rounded-lg">
                <div className="flex flex-col items-center text-white">
                  <div className="spinner border-white border-t-transparent"></div>
                  <p className="mt-2 text-sm">Analyzing image...</p>
                </div>
              </div>
            )}
          </div>
          
          {/* Image info */}
          <div className="mt-2 flex items-center text-sm text-gray-600">
            <FileImage className="w-4 h-4 mr-1" />
            Image selected
          </div>
        </div>
      )}

      {/* Error message */}
      {error && (
        <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
          <div className="flex items-start">
            <AlertCircle className="w-5 h-5 text-red-500 mt-0.5 mr-2 flex-shrink-0" />
            <div>
              <p className="text-sm font-medium text-red-800">Upload Error</p>
              <p className="text-sm text-red-600 mt-1">{error}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ImageUploader;