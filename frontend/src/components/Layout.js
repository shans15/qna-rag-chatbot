import React from 'react';
import { Outlet, NavLink } from 'react-router-dom';
import { useApi } from '../contexts/ApiContext';

const Layout = () => {
  const { loading, error } = useApi();

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="bg-primary-700 text-white shadow-md">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              className="h-8 w-8"
              viewBox="0 0 20 20"
              fill="currentColor"
            >
              <path
                fillRule="evenodd"
                d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-8-3a1 1 0 00-.867.5 1 1 0 11-1.731-1A3 3 0 0113 8a3.001 3.001 0 01-2 2.83V11a1 1 0 11-2 0v-1a1 1 0 011-1 1 1 0 100-2zm0 8a1 1 0 100-2 1 1 0 000 2z"
                clipRule="evenodd"
              />
            </svg>
            <h1 className="text-xl font-bold">RAG Chatbot</h1>
          </div>
          <nav className="flex space-x-4">
            <NavLink
              to="/"
              className={({ isActive }) =>
                isActive
                  ? 'font-medium text-white underline'
                  : 'text-primary-100 hover:text-white'
              }
              end
            >
              Chat
            </NavLink>
            <NavLink
              to="/documents"
              className={({ isActive }) =>
                isActive
                  ? 'font-medium text-white underline'
                  : 'text-primary-100 hover:text-white'
              }
            >
              Documents
            </NavLink>
            <NavLink
              to="/providers"
              className={({ isActive }) =>
                isActive
                  ? 'font-medium text-white underline'
                  : 'text-primary-100 hover:text-white'
              }
            >
              Providers
            </NavLink>
            <NavLink
              to="/about"
              className={({ isActive }) =>
                isActive
                  ? 'font-medium text-white underline'
                  : 'text-primary-100 hover:text-white'
              }
            >
              About
            </NavLink>
          </nav>
        </div>
      </header>

      {/* Main content */}
      <main className="flex-grow container mx-auto px-4 py-8">
        {/* Loading indicator */}
        {loading && (
          <div className="fixed top-4 right-4 bg-primary-600 text-white px-4 py-2 rounded-md shadow-md z-50">
            <div className="flex items-center space-x-2">
              <svg
                className="animate-spin h-5 w-5 text-white"
                xmlns="http://www.w3.org/2000/svg"
                fill="none"
                viewBox="0 0 24 24"
              >
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                ></circle>
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                ></path>
              </svg>
              <span>Loading...</span>
            </div>
          </div>
        )}

        {/* Error message */}
        {error && (
          <div className="fixed top-4 right-4 bg-red-600 text-white px-4 py-2 rounded-md shadow-md z-50">
            <div className="flex items-center space-x-2">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                className="h-5 w-5"
                viewBox="0 0 20 20"
                fill="currentColor"
              >
                <path
                  fillRule="evenodd"
                  d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z"
                  clipRule="evenodd"
                />
              </svg>
              <span>{error}</span>
            </div>
          </div>
        )}

        {/* Page content */}
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="bg-gray-100 border-t border-gray-200 py-4">
        <div className="container mx-auto px-4 text-center text-gray-600 text-sm">
          <p>RAG Chatbot - PDF/Website Q&A System</p>
          <p className="mt-1">
            Built with LangChain, OpenAI, FastAPI, React, and more
          </p>
        </div>
      </footer>
    </div>
  );
};

export default Layout;