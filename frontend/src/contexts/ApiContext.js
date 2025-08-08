import React, { createContext, useContext, useState } from 'react';
import axios from 'axios';

// Create context
const ApiContext = createContext();

// API base URL
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

// Create provider component
export const ApiProvider = ({ children }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Create axios instance
  const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
      'Content-Type': 'application/json',
    },
  });

  // Chat API
  const sendMessage = async (question, chatHistory = []) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.post('/chat', {
        question,
        chat_history: chatHistory,
      });
      setLoading(false);
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred');
      setLoading(false);
      throw err;
    }
  };

  // Document API
  const uploadDocument = async (file) => {
    setLoading(true);
    setError(null);

    // Create form data
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post(`${API_BASE_URL}/documents/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setLoading(false);
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred');
      setLoading(false);
      throw err;
    }
  };

  const listDocuments = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.get('/documents');
      setLoading(false);
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred');
      setLoading(false);
      throw err;
    }
  };

  const deleteDocument = async (documentId) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.delete(`/documents/${documentId}`);
      setLoading(false);
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred');
      setLoading(false);
      throw err;
    }
  };

  // Website processing API
  const processWebsite = async (url) => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.post('/websites/process', { url });
      setLoading(false);
      return response.data;
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred');
      setLoading(false);
      throw err;
    }
  };

  // Health check API
  const checkHealth = async () => {
    try {
      const response = await api.get('/health');
      return response.data;
    } catch (err) {
      console.error('Health check failed:', err);
      return { status: 'unhealthy' };
    }
  };

  // Context value
  const value = {
    loading,
    error,
    sendMessage,
    uploadDocument,
    listDocuments,
    deleteDocument,
    processWebsite,
    checkHealth,
  };

  return <ApiContext.Provider value={value}>{children}</ApiContext.Provider>;
};

// Custom hook to use the API context
export const useApi = () => {
  const context = useContext(ApiContext);
  if (context === undefined) {
    throw new Error('useApi must be used within an ApiProvider');
  }
  return context;
};