import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

/**
 * API Client Configuration
 */
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Get system status
 */
export const getStatus = async () => {
  try {
    const response = await apiClient.get('/status');
    return response.data;
  } catch (error) {
    console.error('Error fetching status:', error);
    throw error;
  }
};

/**
 * Get fire alerts
 */
export const getAlerts = async (limit = 50) => {
  try {
    const response = await apiClient.get('/alerts', {
      params: { limit },
    });
    return response.data;
  } catch (error) {
    console.error('Error fetching alerts:', error);
    throw error;
  }
};

/**
 * Clear alerts
 */
export const clearAlerts = async () => {
  try {
    const response = await apiClient.post('/alerts/clear');
    return response.data;
  } catch (error) {
    console.error('Error clearing alerts:', error);
    throw error;
  }
};

/**
 * Get timing-focused alert report
 */
export const getAlertReport = async () => {
  try {
    const response = await apiClient.get('/alerts/report');
    return response.data;
  } catch (error) {
    console.error('Error fetching alert report:', error);
    throw error;
  }
};

/**
 * Upload video file
 */
export const uploadVideo = async (file) => {
  try {
    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post('/upload-video', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    console.error('Error uploading video:', error);
    throw error;
  }
};

export default apiClient;
