import React from 'react';

const AboutPage = () => {
  return (
    <div className="max-w-4xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">About RAG Chatbot</h2>

      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <h3 className="text-lg font-semibold mb-4">Project Overview</h3>
        <p className="text-gray-700 mb-4">
          This project demonstrates a comprehensive Retrieval-Augmented Generation (RAG) chatbot
          built with modern AI/ML technologies, showcasing enterprise-level software engineering practices,
          cloud-native deployment, and DevOps methodologies.
        </p>
        <p className="text-gray-700">
          The system allows you to upload documents (PDFs, text files) or process websites,
          and then ask questions about their content. The AI will retrieve relevant information
          from your documents and generate accurate answers based on that context.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">Technology Stack</h3>
          
          <div className="mb-4">
            <h4 className="font-medium text-gray-800 mb-2">Backend (Python)</h4>
            <ul className="list-disc pl-5 text-gray-700 space-y-1">
              <li>LangChain: RAG pipeline and document processing</li>
              <li>OpenAI: Large Language Model integration</li>
              <li>FastAPI: High-performance async API framework</li>
              <li>Chroma: Vector database for embeddings</li>
              <li>Pydantic: Data validation and settings management</li>
            </ul>
          </div>
          
          <div>
            <h4 className="font-medium text-gray-800 mb-2">Frontend (React)</h4>
            <ul className="list-disc pl-5 text-gray-700 space-y-1">
              <li>React 18: Modern component-based UI</li>
              <li>Axios: HTTP client for API communication</li>
              <li>Tailwind CSS: Utility-first styling</li>
              <li>Custom Hooks: Advanced React patterns</li>
            </ul>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">Key Features</h3>
          <ul className="list-disc pl-5 text-gray-700 space-y-2">
            <li>Document processing (PDF, TXT, HTML)</li>
            <li>Website content extraction</li>
            <li>Semantic search with vector embeddings</li>
            <li>Context-aware question answering</li>
            <li>Source attribution for transparency</li>
            <li>Confidence scoring</li>
            <li>Conversation history</li>
            <li>Responsive design for all devices</li>
          </ul>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <h3 className="text-lg font-semibold mb-4">How It Works</h3>
        
        <div className="space-y-4">
          <div className="flex items-start">
            <div className="bg-primary-100 text-primary-800 rounded-full w-8 h-8 flex items-center justify-center font-bold mr-3 flex-shrink-0">
              1
            </div>
            <div>
              <h4 className="font-medium text-gray-800 mb-1">Document Processing</h4>
              <p className="text-gray-700">
                When you upload a document or provide a website URL, the system extracts the text content,
                splits it into manageable chunks, and creates vector embeddings using OpenAI's embedding model.
                These embeddings capture the semantic meaning of the text.
              </p>
            </div>
          </div>
          
          <div className="flex items-start">
            <div className="bg-primary-100 text-primary-800 rounded-full w-8 h-8 flex items-center justify-center font-bold mr-3 flex-shrink-0">
              2
            </div>
            <div>
              <h4 className="font-medium text-gray-800 mb-1">Retrieval</h4>
              <p className="text-gray-700">
                When you ask a question, the system converts your query into the same vector space
                and finds the most semantically similar chunks from your documents using the Chroma vector database.
                This retrieval step ensures that only relevant context is used to answer your question.
              </p>
            </div>
          </div>
          
          <div className="flex items-start">
            <div className="bg-primary-100 text-primary-800 rounded-full w-8 h-8 flex items-center justify-center font-bold mr-3 flex-shrink-0">
              3
            </div>
            <div>
              <h4 className="font-medium text-gray-800 mb-1">Generation</h4>
              <p className="text-gray-700">
                The retrieved context is sent to the OpenAI language model along with your question.
                The model generates a comprehensive answer based solely on the provided context,
                ensuring accuracy and relevance. The system also tracks the sources used to generate
                the answer for transparency.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AboutPage;