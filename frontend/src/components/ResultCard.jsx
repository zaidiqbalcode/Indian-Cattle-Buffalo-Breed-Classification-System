import React from 'react';
import { CheckCircle, AlertCircle, Info, ExternalLink } from 'lucide-react';

const ResultCard = ({ result, breedInfo, loading }) => {
  if (loading) {
    return (
      <div className="card animate-fade-in">
        <div className="card-body text-center py-8">
          <div className="spinner mx-auto mb-4"></div>
          <p className="text-gray-600">Analyzing image...</p>
        </div>
      </div>
    );
  }

  if (!result) {
    return null;
  }

  const { predictions, top_prediction, confidence_threshold_met, processing_time } = result;

  const getConfidenceBadgeClass = (confidence) => {
    if (confidence >= 0.8) return 'badge-success';
    if (confidence >= 0.5) return 'badge-warning';
    return 'badge-info';
  };

  const getAnimalIcon = (type) => {
    return type === 'cattle' ? '🐄' : '🐃';
  };

  return (
    <div className="space-y-4 animate-fade-in">
      {/* Main Result */}
      <div className="card">
        <div className="card-header">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">
              Classification Result
            </h3>
            <div className="flex items-center text-sm text-gray-500">
              {confidence_threshold_met ? (
                <CheckCircle className="w-4 h-4 text-green-500 mr-1" />
              ) : (
                <AlertCircle className="w-4 h-4 text-yellow-500 mr-1" />
              )}
              {(processing_time * 1000).toFixed(0)}ms
            </div>
          </div>
        </div>
        
        <div className="card-body">
          <div className="flex items-start space-x-4">
            <div className="text-4xl">
              {breedInfo ? getAnimalIcon(breedInfo.type) : '🐄'}
            </div>
            
            <div className="flex-1">
              <div className="flex items-center space-x-2 mb-2">
                <h4 className="text-xl font-bold text-gray-900">
                  {top_prediction.breed}
                </h4>
                <span className={`badge ${getConfidenceBadgeClass(top_prediction.confidence)}`}>
                  {(top_prediction.confidence * 100).toFixed(1)}%
                </span>
              </div>
              
              {breedInfo && (
                <div className="text-sm text-gray-600 space-y-1">
                  <p><span className="font-medium">Type:</span> {breedInfo.type}</p>
                  <p><span className="font-medium">Origin:</span> {breedInfo.origin}</p>
                  <p><span className="font-medium">Primary Use:</span> {breedInfo.primary_use}</p>
                </div>
              )}
              
              {!confidence_threshold_met && (
                <div className="mt-3 p-2 bg-yellow-50 border border-yellow-200 rounded">
                  <div className="flex items-start">
                    <Info className="w-4 h-4 text-yellow-600 mt-0.5 mr-2 flex-shrink-0" />
                    <p className="text-sm text-yellow-800">
                      Low confidence prediction. Consider using a clearer image for better results.
                    </p>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* All Predictions */}
      <div className="card">
        <div className="card-header">
          <h4 className="font-semibold text-gray-900">Top Predictions</h4>
        </div>
        <div className="card-body">
          <div className="space-y-3">
            {predictions.map((prediction, index) => (
              <div
                key={index}
                className={`flex items-center justify-between p-3 rounded-lg border ${
                  index === 0 ? 'border-primary-200 bg-primary-50' : 'border-gray-200 bg-gray-50'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <div className={`
                    w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium
                    ${index === 0 ? 'bg-primary-600 text-white' : 'bg-gray-400 text-white'}
                  `}>
                    {prediction.rank}
                  </div>
                  <span className="font-medium text-gray-900">{prediction.breed}</span>
                </div>
                <div className="text-right">
                  <span className={`badge ${getConfidenceBadgeClass(prediction.confidence)}`}>
                    {(prediction.confidence * 100).toFixed(1)}%
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Breed Information */}
      {breedInfo && (
        <div className="card">
          <div className="card-header">
            <h4 className="font-semibold text-gray-900">Breed Information</h4>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              <p className="text-gray-700">{breedInfo.description}</p>
              
              {breedInfo.characteristics && breedInfo.characteristics.length > 0 && (
                <div>
                  <h5 className="font-medium text-gray-900 mb-2">Key Characteristics:</h5>
                  <div className="flex flex-wrap gap-2">
                    {breedInfo.characteristics.map((characteristic, index) => (
                      <span
                        key={index}
                        className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-sm"
                      >
                        {characteristic}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              
              {breedInfo.average_weight && (
                <div className="grid grid-cols-2 gap-4">
                  {breedInfo.average_weight.male && (
                    <div>
                      <span className="font-medium text-gray-900">Male Weight:</span>
                      <p className="text-gray-700">{breedInfo.average_weight.male} kg</p>
                    </div>
                  )}
                  {breedInfo.average_weight.female && (
                    <div>
                      <span className="font-medium text-gray-900">Female Weight:</span>
                      <p className="text-gray-700">{breedInfo.average_weight.female} kg</p>
                    </div>
                  )}
                </div>
              )}
              
              {breedInfo.milk_yield && (
                <div>
                  <span className="font-medium text-gray-900">Milk Yield:</span>
                  <p className="text-gray-700">{breedInfo.milk_yield}</p>
                </div>
              )}
              
              {breedInfo.image_url && (
                <div>
                  <a
                    href={breedInfo.image_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center text-primary-600 hover:text-primary-700"
                  >
                    View Reference Image
                    <ExternalLink className="w-4 h-4 ml-1" />
                  </a>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ResultCard;