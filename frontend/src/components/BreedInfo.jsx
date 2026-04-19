import React, { useState, useEffect } from 'react';
import { Search, Filter, Beef, Info, MapPin, Milk } from 'lucide-react';
import { breedAPI, handleAPIError } from '../services/api';

const BreedInfo = () => {
  const [breeds, setBreeds] = useState([]);
  const [filteredBreeds, setFilteredBreeds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [typeFilter, setTypeFilter] = useState('all');
  const [selectedBreed, setSelectedBreed] = useState(null);

  useEffect(() => {
    loadBreeds();
  }, []);

  useEffect(() => {
    filterBreeds();
  }, [breeds, searchTerm, typeFilter]);

  const loadBreeds = async () => {
    try {
      setLoading(true);
      const response = await breedAPI.getBreeds();
      setBreeds(response.breeds);
      setError(null);
    } catch (err) {
      const errorInfo = handleAPIError(err);
      setError(errorInfo.message);
    } finally {
      setLoading(false);
    }
  };

  const filterBreeds = () => {
    let filtered = breeds;

    // Filter by type
    if (typeFilter !== 'all') {
      filtered = filtered.filter(breed => breed.type === typeFilter);
    }

    // Filter by search term
    if (searchTerm) {
      filtered = filtered.filter(breed =>
        breed.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        breed.origin.toLowerCase().includes(searchTerm.toLowerCase()) ||
        breed.description.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    setFilteredBreeds(filtered);
  };

  const getAnimalIcon = (type) => {
    return type === 'cattle' ? '🐄' : '🐃';
  };

  const getPrimaryUseColor = (use) => {
    switch (use) {
      case 'dairy': return 'bg-blue-100 text-blue-800';
      case 'draft': return 'bg-orange-100 text-orange-800';
      case 'dual_purpose': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="spinner"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-8">
        <div className="text-red-600 mb-4">{error}</div>
        <button
          onClick={loadBreeds}
          className="btn-primary"
        >
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Indian Cattle & Buffalo Breeds</h1>
        <p className="text-gray-600">
          Explore {breeds.length} different breeds with detailed information
        </p>
      </div>

      {/* Search and Filter */}
      <div className="flex flex-col md:flex-row gap-4">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
          <input
            type="text"
            placeholder="Search breeds by name, origin, or description..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
        
        <div className="relative">
          <Filter className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
            className="pl-10 pr-8 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 appearance-none bg-white"
          >
            <option value="all">All Types</option>
            <option value="cattle">Cattle Only</option>
            <option value="buffalo">Buffalo Only</option>
          </select>
        </div>
      </div>

      {/* Results count */}
      <div className="text-sm text-gray-600">
        Showing {filteredBreeds.length} of {breeds.length} breeds
      </div>

      {/* Breed Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredBreeds.map((breed) => (
          <div
            key={breed.name}
            className="card hover:shadow-lg transition-shadow duration-200 cursor-pointer"
            onClick={() => setSelectedBreed(breed)}
          >
            <div className="card-body">
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center space-x-2">
                  <span className="text-2xl">{getAnimalIcon(breed.type)}</span>
                  <div>
                    <h3 className="font-semibold text-gray-900">{breed.name}</h3>
                    <p className="text-sm text-gray-600 capitalize">{breed.type}</p>
                  </div>
                </div>
                <span className={`badge ${getPrimaryUseColor(breed.primary_use)}`}>
                  {breed.primary_use.replace('_', ' ')}
                </span>
              </div>
              
              <p className="text-gray-700 text-sm mb-3 line-clamp-2">
                {breed.description}
              </p>
              
              <div className="space-y-2 text-sm">
                <div className="flex items-center text-gray-600">
                  <MapPin className="w-4 h-4 mr-2" />
                  {breed.origin}
                </div>
                
                {breed.milk_yield && (
                  <div className="flex items-center text-gray-600">
                    <Milk className="w-4 h-4 mr-2" />
                    {breed.milk_yield}
                  </div>
                )}
              </div>
              
              {breed.characteristics && breed.characteristics.length > 0 && (
                <div className="mt-3">
                  <div className="flex flex-wrap gap-1">
                    {breed.characteristics.slice(0, 2).map((char, index) => (
                      <span
                        key={index}
                        className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs"
                      >
                        {char}
                      </span>
                    ))}
                    {breed.characteristics.length > 2 && (
                      <span className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs">
                        +{breed.characteristics.length - 2} more
                      </span>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* No results */}
      {filteredBreeds.length === 0 && (
        <div className="text-center py-8">
          <Beef className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <p className="text-gray-600">No breeds found matching your criteria</p>
        </div>
      )}

      {/* Breed Detail Modal */}
      {selectedBreed && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <span className="text-3xl">{getAnimalIcon(selectedBreed.type)}</span>
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900">{selectedBreed.name}</h2>
                    <p className="text-gray-600 capitalize">{selectedBreed.type}</p>
                  </div>
                </div>
                <button
                  onClick={() => setSelectedBreed(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
              
              <div className="space-y-4">
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">Description</h3>
                  <p className="text-gray-700">{selectedBreed.description}</p>
                </div>
                
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <span className="font-medium text-gray-900">Origin:</span>
                    <p className="text-gray-700">{selectedBreed.origin}</p>
                  </div>
                  <div>
                    <span className="font-medium text-gray-900">Primary Use:</span>
                    <p className="text-gray-700 capitalize">{selectedBreed.primary_use.replace('_', ' ')}</p>
                  </div>
                </div>
                
                {selectedBreed.average_weight && (
                  <div className="grid grid-cols-2 gap-4">
                    {selectedBreed.average_weight.male && (
                      <div>
                        <span className="font-medium text-gray-900">Male Weight:</span>
                        <p className="text-gray-700">{selectedBreed.average_weight.male} kg</p>
                      </div>
                    )}
                    {selectedBreed.average_weight.female && (
                      <div>
                        <span className="font-medium text-gray-900">Female Weight:</span>
                        <p className="text-gray-700">{selectedBreed.average_weight.female} kg</p>
                      </div>
                    )}
                  </div>
                )}
                
                {selectedBreed.milk_yield && (
                  <div>
                    <span className="font-medium text-gray-900">Milk Yield:</span>
                    <p className="text-gray-700">{selectedBreed.milk_yield}</p>
                  </div>
                )}
                
                {selectedBreed.characteristics && selectedBreed.characteristics.length > 0 && (
                  <div>
                    <h3 className="font-semibold text-gray-900 mb-2">Characteristics</h3>
                    <div className="flex flex-wrap gap-2">
                      {selectedBreed.characteristics.map((characteristic, index) => (
                        <span
                          key={index}
                          className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
                        >
                          {characteristic}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default BreedInfo;