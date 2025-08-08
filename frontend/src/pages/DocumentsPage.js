import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useApi } from '../contexts/ApiContext';

const DocumentsPage = () => {
  const { uploadDocument, listDocuments, deleteDocument, processWebsite } = useApi();
  const [documents, setDocuments] = useState([]);
  const [dragActive, setDragActive] = useState(false);
  const [websiteUrl, setWebsiteUrl] = useState('');
  const [uploadError, setUploadError] = useState(null);
  const [websiteError, setWebsiteError] = useState(null);
  const [uploadSuccess, setUploadSuccess] = useState(null);
  const [websiteSuccess, setWebsiteSuccess] = useState(null);
  const fileInputRef = useRef(null);

  const fetchDocuments = useCallback(async () => {
    try {
      const docs = await listDocuments();
      setDocuments(docs);
    } catch (error) {
      console.error('Error fetching documents:', error);
    }
  }, [listDocuments]);

  // Load documents on component mount
  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files[0]);
    }
  };

  const handleFileUpload = async (file) => {
    setUploadError(null);
    setUploadSuccess(null);
    try {
      await uploadDocument(file);
      setUploadSuccess(`Successfully uploaded ${file.name}`);
      fetchDocuments();
      // Clear success message after 3 seconds
      setTimeout(() => setUploadSuccess(null), 3000);
    } catch (error) {
      console.error('Error uploading document:', error);
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to upload document';
      setUploadError(errorMessage);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFileUpload(e.target.files[0]);
    }
  };

  const handleDeleteDocument = async (documentId) => {
    if (window.confirm('Are you sure you want to delete this document?')) {
      try {
        await deleteDocument(documentId);
        fetchDocuments();
      } catch (error) {
        console.error('Error deleting document:', error);
      }
    }
  };

  const handleWebsiteProcess = async (e) => {
    e.preventDefault();
    if (!websiteUrl) return;

    setWebsiteError(null);
    setWebsiteSuccess(null);
    try {
      await processWebsite(websiteUrl);
      setWebsiteSuccess(`Successfully processed ${websiteUrl}`);
      setWebsiteUrl('');
      fetchDocuments();
      // Clear success message after 3 seconds
      setTimeout(() => setWebsiteSuccess(null), 3000);
    } catch (error) {
      console.error('Error processing website:', error);
      const errorMessage = error.response?.data?.detail || error.message || 'Failed to process website';
      setWebsiteError(errorMessage);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  return (
    <div className="max-w-4xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Document Management</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* File upload section */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">Upload PDF or Text Document</h3>
          {uploadError && (
            <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
              {uploadError}
            </div>
          )}
          {uploadSuccess && (
            <div className="mb-4 p-3 bg-green-100 border border-green-400 text-green-700 rounded">
              {uploadSuccess}
            </div>
          )}
          <div
            className={`upload-area ${dragActive ? 'bg-blue-50 border-blue-300' : ''}`}
            onDragEnter={handleDrag}
            onDragOver={handleDrag}
            onDragLeave={handleDrag}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current.click()}
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="h-12 w-12 mx-auto text-gray-400 mb-3"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={1.5}
                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
              />
            </svg>
            <p className="text-gray-600 mb-1">Drag & drop a file here, or click to select</p>
            <p className="text-gray-500 text-sm">Supports PDF, TXT, MD, HTML</p>
            <input
              ref={fileInputRef}
              type="file"
              className="hidden"
              accept=".pdf,.txt,.md,.html"
              onChange={handleFileChange}
            />
          </div>
        </div>

        {/* Website processing section */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">Process Website Content</h3>
          {websiteError && (
            <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
              {websiteError}
            </div>
          )}
          {websiteSuccess && (
            <div className="mb-4 p-3 bg-green-100 border border-green-400 text-green-700 rounded">
              {websiteSuccess}
            </div>
          )}
          <form onSubmit={handleWebsiteProcess}>
            <div className="mb-4">
              <label htmlFor="websiteUrl" className="block text-gray-700 mb-2">
                Website URL
              </label>
              <input
                type="url"
                id="websiteUrl"
                value={websiteUrl}
                onChange={(e) => setWebsiteUrl(e.target.value)}
                placeholder="https://example.com"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                required
              />
            </div>
            <button
              type="submit"
              className="w-full bg-primary-600 text-white py-2 px-4 rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2"
            >
              Process Website
            </button>
          </form>
        </div>
      </div>

      {/* Document list */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold mb-4">Your Documents</h3>
        {documents.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <p>No documents uploaded yet.</p>
            <p className="text-sm mt-1">Upload documents to start asking questions about them.</p>
          </div>
        ) : (
          <div className="space-y-4">
            {documents.map((doc) => (
              <div key={doc.document_id} className="document-card">
                <div className="flex justify-between items-start">
                  <div>
                    <h4 className="font-medium text-gray-800">
                      {doc.filename || doc.source_url || 'Unnamed Document'}
                    </h4>
                    <p className="text-sm text-gray-500 mt-1">
                      Uploaded: {formatDate(doc.upload_time)}
                    </p>
                    {doc.chunk_count && (
                      <p className="text-xs text-gray-500 mt-1">
                        {doc.chunk_count} chunks indexed
                      </p>
                    )}
                  </div>
                  <button
                    onClick={() => handleDeleteDocument(doc.document_id)}
                    className="text-red-600 hover:text-red-800"
                    title="Delete document"
                  >
                    <svg
                      xmlns="http://www.w3.org/2000/svg"
                      className="h-5 w-5"
                      viewBox="0 0 20 20"
                      fill="currentColor"
                    >
                      <path
                        fillRule="evenodd"
                        d="M9 2a1 1 0 00-.894.553L7.382 4H4a1 1 0 000 2v10a2 2 0 002 2h8a2 2 0 002-2V6a1 1 0 100-2h-3.382l-.724-1.447A1 1 0 0011 2H9zM7 8a1 1 0 012 0v6a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v6a1 1 0 102 0V8a1 1 0 00-1-1z"
                        clipRule="evenodd"
                      />
                    </svg>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default DocumentsPage;