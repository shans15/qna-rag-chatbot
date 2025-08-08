import React, { useState, useEffect } from 'react';
import axios from 'axios';

const LLMProviderSettings = () => {
  const [providers, setProviders] = useState({});
  const [loading, setLoading] = useState(true);
  const [testResults, setTestResults] = useState({});
  const [testingProvider, setTestingProvider] = useState(null);

  useEffect(() => {
    fetchProviders();
  }, []);

  const fetchProviders = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/advanced/llm/providers');
      setProviders(response.data.providers);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching providers:', error);
      setLoading(false);
    }
  };

  const testProvider = async (providerName) => {
    setTestingProvider(providerName);
    try {
      const response = await axios.post('http://localhost:8000/api/advanced/llm/test', {
        provider: providerName
      });
      setTestResults(prev => ({
        ...prev,
        [providerName]: response.data
      }));
    } catch (error) {
      setTestResults(prev => ({
        ...prev,
        [providerName]: {
          success: false,
          status: 'error',
          test_response: error.message,
          message: 'Failed to test provider'
        }
      }));
    } finally {
      setTestingProvider(null);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'ready': return 'text-green-600';
      case 'needs_api_key': return 'text-yellow-600';
      default: return 'text-gray-600';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'ready': return '✅';
      case 'needs_api_key': return '🔑';
      default: return '❓';
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h2 className="text-2xl font-bold mb-6 text-gray-800">LLM Provider Settings</h2>
      
      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {Object.entries(providers).map(([name, provider]) => (
          <div key={name} className="bg-white rounded-lg shadow-md p-6 border">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold capitalize text-gray-800">
                {name}
              </h3>
              <span className="text-2xl">
                {getStatusIcon(provider.status)}
              </span>
            </div>
            
            <div className="space-y-2 mb-4">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Status:</span>
                <span className={`text-sm font-medium ${getStatusColor(provider.status)}`}>
                  {provider.configured ? 'Configured' : 'Needs API Key'}
                </span>
              </div>
              
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Fine-tuning:</span>
                <span className="text-sm">
                  {provider.supports_fine_tuning ? '✅ Yes' : '❌ No'}
                </span>
              </div>
            </div>
            
            {!provider.configured && (
              <div className="mb-4 p-3 bg-yellow-50 border border-yellow-200 rounded">
                <p className="text-sm text-yellow-800">
                  <strong>Setup Required:</strong> Add your {name.toUpperCase()} API key to environment variables to enable this provider.
                </p>
                <p className="text-xs text-yellow-600 mt-1">
                  Environment variable: {name.toUpperCase()}_API_KEY
                </p>
              </div>
            )}
            
            <button
              onClick={() => testProvider(name)}
              disabled={testingProvider === name}
              className="w-full bg-blue-600 text-white py-2 px-4 rounded hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {testingProvider === name ? (
                <span className="flex items-center justify-center">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Testing...
                </span>
              ) : (
                'Test Provider'
              )}
            </button>
            
            {testResults[name] && (
              <div className="mt-4 p-3 bg-gray-50 border rounded">
                <div className="flex items-center mb-2">
                  <span className={`text-sm font-medium ${
                    testResults[name].success ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {testResults[name].status === 'mock_response' ? '🎭 Mock Response' :
                     testResults[name].success ? '✅ Success' : '❌ Error'}
                  </span>
                </div>
                
                <p className="text-sm text-gray-700 mb-2">
                  {testResults[name].test_response}
                </p>
                
                {testResults[name].message && (
                  <p className="text-xs text-gray-500">
                    {testResults[name].message}
                  </p>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
      
      <div className="mt-8 p-4 bg-blue-50 border border-blue-200 rounded">
        <h3 className="text-lg font-semibold text-blue-800 mb-2">How to Configure Providers</h3>
        <div className="text-sm text-blue-700 space-y-1">
          <p><strong>OpenAI:</strong> Set OPENAI_API_KEY environment variable</p>
          <p><strong>Anthropic:</strong> Set ANTHROPIC_API_KEY environment variable</p>
          <p><strong>Google:</strong> Set GOOGLE_API_KEY environment variable</p>
        </div>
        <p className="text-xs text-blue-600 mt-2">
          Restart the application after adding API keys to see them as configured.
        </p>
      </div>
    </div>
  );
};

export default LLMProviderSettings;