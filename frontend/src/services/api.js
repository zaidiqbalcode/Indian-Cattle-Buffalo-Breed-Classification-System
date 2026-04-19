import axios from 'axios';

// Create axios instance with default config
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  timeout: 30000, // 30 seconds timeout for file uploads
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add any auth headers here if needed
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // Handle common errors
    if (error.response?.status === 401) {
      // Handle unauthorized access
      console.error('Unauthorized access');
    } else if (error.response?.status === 500) {
      console.error('Server error');
    }
    return Promise.reject(error);
  }
);

export default api;

// API service functions
export const breedAPI = {
  // Predict breed from image
  predictBreed: async (file, options = {}) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const params = new URLSearchParams();
    if (options.topK) params.append('top_k', options.topK);
    if (options.confidenceThreshold) params.append('confidence_threshold', options.confidenceThreshold);
    
    const response = await api.post(`/predict?${params}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Get all breeds
  getBreeds: async (breedType = null) => {
    const params = breedType ? { breed_type: breedType } : {};
    const response = await api.get('/breeds', { params });
    return response.data;
  },

  // Get specific breed info
  getBreedInfo: async (breedName) => {
    const response = await api.get(`/breeds/${breedName}`);
    return response.data;
  },

  // Get API statistics
  getStatistics: async () => {
    const response = await api.get('/statistics');
    return response.data;
  },

  // Get model metrics
  getModelMetrics: async () => {
    const response = await api.get('/model/metrics');
    return response.data;
  },

  // Get health check
  getHealth: async () => {
    const response = await api.get('/health');
    return response.data;
  },
};

// Error handling helper
export const handleAPIError = (error) => {
  if (error.response) {
    // Server responded with error status
    const errorData = error.response.data;
    return {
      message: errorData.message || 'An error occurred',
      detail: errorData.detail,
      status: error.response.status,
    };
  } else if (error.request) {
    // Request was made but no response received
    return {
      message: 'No response from server. Please check your connection.',
      detail: 'Network error',
      status: 0,
    };
  } else {
    // Something else happened
    return {
      message: error.message || 'An unexpected error occurred',
      detail: 'Client error',
      status: -1,
    };
  }
};