import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import ChatPage from './pages/ChatPage';
import DocumentsPage from './pages/DocumentsPage';
import AboutPage from './pages/AboutPage';
import LLMProviderSettings from './components/LLMProviderSettings';
import { ApiProvider } from './contexts/ApiContext';

function App() {
  return (
    <ApiProvider>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<ChatPage />} />
          <Route path="documents" element={<DocumentsPage />} />
          <Route path="providers" element={<LLMProviderSettings />} />
          <Route path="about" element={<AboutPage />} />
        </Route>
      </Routes>
    </ApiProvider>
  );
}

export default App;