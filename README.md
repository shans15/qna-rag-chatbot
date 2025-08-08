# RAG Chatbot - PDF/Website Q&A System

A comprehensive Retrieval-Augmented Generation (RAG) chatbot built with modern AI/ML technologies, showcasing enterprise-level software engineering practices, cloud-native deployment, and DevOps methodologies.

## Project Overview

This project demonstrates a complete RAG system that allows users to upload documents (PDFs, text files) or process websites, and then ask questions about their content. The AI retrieves relevant information from the documents and generates accurate answers based on that context.

## Technology Stack

### Backend (Python)
- **LangChain**: RAG pipeline and document processing
- **OpenAI**: Large Language Model integration
- **FastAPI**: High-performance async API framework
- **Chroma**: Vector database for embeddings
- **Pydantic**: Data validation and settings management

### Frontend (React)
- **React 18**: Modern component-based UI
- **Axios**: HTTP client for API communication
- **Tailwind CSS**: Utility-first styling
- **Custom Hooks**: Advanced React patterns

### Infrastructure & DevOps
- **Docker**: Containerization with multi-stage builds
- **Kubernetes**: Container orchestration
- **AWS EKS**: Managed Kubernetes service
- **Terraform**: Infrastructure as Code
- **GitHub Actions**: CI/CD pipeline
- **Prometheus**: Monitoring and alerting

## Prerequisites

- Python 3.9+
- Node.js 18+
- Docker and Docker Compose
- OpenAI API key
- AWS CLI (for cloud deployment)
- kubectl (for Kubernetes)

## Getting Started

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/qna-rag.git
   cd qna-rag
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env file and add your OpenAI API key
   ```

3. **Run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000/api
   - API Documentation: http://localhost:8000/docs

### Manual Setup (Development)

1. **Set up the backend**
   ```bash
   # Create a virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Run the backend
   cd backend
   uvicorn app:app --reload
   ```

2. **Set up the frontend**
   ```bash
   cd frontend
   npm install
   npm start
   ```

## Usage

1. **Upload Documents**
   - Navigate to the Documents page
   - Upload PDF or text files
   - Or enter a website URL to process

2. **Ask Questions**
   - Go to the Chat page
   - Type your question in the input field
   - View the AI's response with source references

## Cloud Deployment

### AWS EKS Deployment

1. **Set up infrastructure with Terraform**
   ```bash
   cd terraform
   terraform init
   terraform apply
   ```

2. **Configure GitHub Secrets**
   - AWS_ACCESS_KEY_ID
   - AWS_SECRET_ACCESS_KEY
   - AWS_REGION
   - ECR_REPOSITORY_BACKEND
   - ECR_REPOSITORY_FRONTEND
   - EKS_CLUSTER_NAME
   - OPENAI_API_KEY

3. **Deploy with GitHub Actions**
   - Push to the main branch to trigger the CI/CD pipeline
   - The workflow will build, test, and deploy the application

## Key Features Demonstrated

### Software Engineering Excellence
- Object-Oriented Programming: Abstract base classes, inheritance, composition
- Design Patterns: Strategy pattern for document processors, Factory pattern for components
- Data Structures: Efficient handling of vectors, documents, and chat history
- Algorithms: Similarity search, text chunking, confidence scoring
- Error Handling: Comprehensive exception management and logging

### AI/ML Technologies
- LangChain Integration: Document loaders, text splitters, retrieval chains
- Vector Databases: Chroma for semantic search
- Prompt Engineering: Custom prompts for better responses
- RAG Implementation: Complete retrieval-augmented generation pipeline

### Modern Web Development
- React Best Practices: Hooks, context, component composition
- API Design: RESTful endpoints with proper validation
- State Management: Local storage, session management
- Responsive Design: Mobile-first approach with Tailwind CSS

### Cloud-Native Engineering
- Containerization: Multi-stage Docker builds
- Orchestration: Kubernetes manifests with health checks
- Infrastructure as Code: Terraform for AWS resources
- Microservices: Scalable, loosely-coupled architecture

### DevOps & CI/CD
- Automated Testing: Unit tests, integration tests, security scans
- Code Quality: Linting, formatting, vulnerability scanning
- Deployment Pipeline: Automated staging and production deployments
- Monitoring: Prometheus metrics and alerting

## Project Structure

```
├── .github/workflows    # GitHub Actions CI/CD workflows
├── backend/             # Python FastAPI backend
│   ├── services/        # Core services (RAG, document processing)
│   ├── app.py          # Main application entry point
│   ├── config.py       # Configuration management
│   └── Dockerfile      # Backend container definition
├── frontend/           # React frontend
│   ├── public/         # Static assets
│   ├── src/            # React source code
│   │   ├── components/ # Reusable UI components
│   │   ├── contexts/   # React contexts for state management
│   │   ├── pages/      # Page components
│   │   └── App.js      # Main application component
│   ├── Dockerfile      # Frontend container definition
│   └── nginx.conf      # Nginx configuration for serving the frontend
├── kubernetes/         # Kubernetes manifests
├── terraform/          # Terraform IaC for AWS resources
├── .env.example        # Example environment variables
├── docker-compose.yml  # Local development setup
└── requirements.txt    # Python dependencies
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgements

- [LangChain](https://github.com/hwchase17/langchain)
- [OpenAI](https://openai.com/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://reactjs.org/)
- [Tailwind CSS](https://tailwindcss.com/)
- [Chroma](https://www.trychroma.com/)