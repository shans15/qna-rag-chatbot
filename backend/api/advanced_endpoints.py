from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import logging

from services.llm_factory import LLMFactory
from services.fine_tuning_service import FineTuningService, FineTuningJob
from services.ai_agents_service import AIAgentsService, AgentTask
from services.advanced_ml_service import AdvancedMLService
from services.rag_service import RAGService
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter(tags=["advanced"])

# Dependency injection
def get_fine_tuning_service():
    return FineTuningService()

def get_ai_agents_service():
    return AIAgentsService()

def get_advanced_ml_service():
    return AdvancedMLService()

# Pydantic models
class LLMProviderRequest(BaseModel):
    provider: str
    model_name: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None

class FineTuningRequest(BaseModel):
    training_data: List[Dict[str, str]]
    model: str = "gpt-3.5-turbo"
    validation_data: Optional[List[Dict[str, str]]] = None
    hyperparameters: Optional[Dict[str, Any]] = None

class AgentTaskRequest(BaseModel):
    agent_type: str
    description: str
    task_id: Optional[str] = None

class MLModelRequest(BaseModel):
    model_id: str
    framework: str
    task_type: str
    config: Optional[Dict[str, Any]] = None

class MLTrainingRequest(BaseModel):
    model_id: str
    training_data: List[Any]
    labels: List[Any]
    training_config: Optional[Dict[str, Any]] = None

# LLM Provider Endpoints
@router.get("/llm/providers")
async def list_llm_providers():
    """List all available LLM providers with their configuration status"""
    try:
        providers = LLMFactory.list_providers()
        provider_status = {}
        
        for provider_name in providers:
            provider = LLMFactory.get_provider(provider_name)
            provider_status[provider_name] = {
                "name": provider_name,
                "configured": provider.is_configured(),
                "supports_fine_tuning": provider.supports_fine_tuning(),
                "status": "ready" if provider.is_configured() else "needs_api_key"
            }
        
        framework_info = {
            'tensorflow': True,  # Simplified - would check actual availability
            'pytorch': True,
            'sklearn': True
        }
        
        return {
            "providers": provider_status,
            "frameworks": framework_info,
            "default_provider": settings.default_llm_provider
        }
    except Exception as e:
        logger.error(f"Error listing providers: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/llm/test")
async def test_llm_provider(request: LLMProviderRequest):
    """Test an LLM provider with a simple query"""
    try:
        provider = LLMFactory.get_provider(request.provider)
        if not provider:
            raise HTTPException(status_code=404, detail=f"Provider {request.provider} not found")
        
        # Check if provider is configured
        if not provider.is_configured():
            test_query = "Hello, can you confirm you're working?"
            mock_response = provider.get_mock_response(test_query)
            return {
                "success": True,
                "provider": request.provider,
                "status": "mock_response",
                "test_response": mock_response,
                "message": "Provider not configured. Please add API key to test actual functionality."
            }
        
        # Create a temporary RAG service with the specified provider
        rag_service = RAGService(llm_provider=request.provider)
        await rag_service.initialize()
        
        # Test with a simple query
        test_query = "Hello, can you confirm you're working?"
        response = await rag_service.generate_answer(test_query, [])
        
        return {
            "success": True,
            "provider": request.provider,
            "status": "success",
            "test_response": response.get("answer", "No response")
        }
    except Exception as e:
        logger.error(f"Error testing provider {request.provider}: {str(e)}")
        return {
            "success": False,
            "provider": request.provider,
            "status": "error",
            "test_response": str(e),
            "message": "An error occurred while testing the provider."
        }

# Fine-tuning Endpoints
@router.post("/fine-tuning/create")
async def create_fine_tuning_job(
    request: FineTuningRequest,
    background_tasks: BackgroundTasks,
    service: FineTuningService = Depends(get_fine_tuning_service)
):
    """Create a fine-tuning job"""
    if not settings.enable_fine_tuning:
        raise HTTPException(status_code=403, detail="Fine-tuning is disabled")
    
    try:
        # Prepare training data
        training_file = service.prepare_training_data(
            request.training_data,
            f"training_{len(request.training_data)}_examples.jsonl"
        )
        
        # Upload training file
        training_file_id = service.upload_training_file(training_file)
        
        # Create fine-tuning job
        job = service.create_fine_tuning_job(
            training_file_id=training_file_id,
            model=request.model,
            hyperparameters=request.hyperparameters
        )
        
        return {
            "job_id": job.job_id,
            "status": job.status,
            "model": job.model,
            "created_at": job.created_at.isoformat()
        }
    except Exception as e:
        logger.error(f"Error creating fine-tuning job: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/fine-tuning/jobs")
async def list_fine_tuning_jobs(
    service: FineTuningService = Depends(get_fine_tuning_service)
):
    """List all fine-tuning jobs"""
    if not settings.enable_fine_tuning:
        raise HTTPException(status_code=403, detail="Fine-tuning is disabled")
    
    try:
        jobs = service.list_jobs()
        return {
            "jobs": [
                {
                    "job_id": job.job_id,
                    "model": job.model,
                    "status": job.status,
                    "created_at": job.created_at.isoformat(),
                    "fine_tuned_model": job.fine_tuned_model
                }
                for job in jobs
            ]
        }
    except Exception as e:
        logger.error(f"Error listing fine-tuning jobs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/fine-tuning/jobs/{job_id}")
async def get_fine_tuning_job(
    job_id: str,
    service: FineTuningService = Depends(get_fine_tuning_service)
):
    """Get fine-tuning job status"""
    if not settings.enable_fine_tuning:
        raise HTTPException(status_code=403, detail="Fine-tuning is disabled")
    
    try:
        job = service.get_job_status(job_id)
        return {
            "job_id": job.job_id,
            "model": job.model,
            "status": job.status,
            "created_at": job.created_at.isoformat(),
            "fine_tuned_model": job.fine_tuned_model,
            "hyperparameters": job.hyperparameters
        }
    except Exception as e:
        logger.error(f"Error getting fine-tuning job: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# AI Agents Endpoints
@router.get("/agents/types")
async def list_agent_types(
    service: AIAgentsService = Depends(get_ai_agents_service)
):
    """List available agent types"""
    if not settings.enable_ai_agents:
        raise HTTPException(status_code=403, detail="AI agents are disabled")
    
    try:
        agents = service.list_agents()
        return {
            "agent_types": agents,
            "descriptions": {
                "research": "Specialized in research and information gathering",
                "analysis": "Specialized in data analysis and insights",
                "writing": "Specialized in content creation and editing",
                "workflow": "Orchestrates complex multi-step workflows"
            }
        }
    except Exception as e:
        logger.error(f"Error listing agent types: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/agents/tasks")
async def create_agent_task(
    request: AgentTaskRequest,
    background_tasks: BackgroundTasks,
    service: AIAgentsService = Depends(get_ai_agents_service)
):
    """Create and execute an agent task"""
    if not settings.enable_ai_agents:
        raise HTTPException(status_code=403, detail="AI agents are disabled")
    
    try:
        # Create task
        task = await service.create_task(
            agent_type=request.agent_type,
            description=request.description,
            task_id=request.task_id
        )
        
        # Execute task in background
        background_tasks.add_task(service.execute_task, task.task_id)
        
        return {
            "task_id": task.task_id,
            "agent_type": task.agent_type,
            "status": task.status,
            "created_at": task.created_at.isoformat()
        }
    except Exception as e:
        logger.error(f"Error creating agent task: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/agents/tasks")
async def list_agent_tasks(
    agent_type: Optional[str] = None,
    service: AIAgentsService = Depends(get_ai_agents_service)
):
    """List agent tasks"""
    if not settings.enable_ai_agents:
        raise HTTPException(status_code=403, detail="AI agents are disabled")
    
    try:
        tasks = service.list_tasks(agent_type=agent_type)
        return {
            "tasks": [
                {
                    "task_id": task.task_id,
                    "agent_type": task.agent_type,
                    "description": task.description,
                    "status": task.status,
                    "created_at": task.created_at.isoformat(),
                    "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                    "error": task.error
                }
                for task in tasks
            ]
        }
    except Exception as e:
        logger.error(f"Error listing agent tasks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/agents/tasks/{task_id}")
async def get_agent_task(
    task_id: str,
    service: AIAgentsService = Depends(get_ai_agents_service)
):
    """Get agent task details"""
    if not settings.enable_ai_agents:
        raise HTTPException(status_code=403, detail="AI agents are disabled")
    
    try:
        task = service.get_task(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        return {
            "task_id": task.task_id,
            "agent_type": task.agent_type,
            "description": task.description,
            "status": task.status,
            "created_at": task.created_at.isoformat(),
            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            "result": task.result,
            "error": task.error
        }
    except Exception as e:
        logger.error(f"Error getting agent task: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Advanced ML Endpoints
@router.get("/ml/frameworks")
async def get_ml_frameworks(
    service: AdvancedMLService = Depends(get_advanced_ml_service)
):
    """Get available ML frameworks"""
    if not settings.enable_advanced_ml:
        raise HTTPException(status_code=403, detail="Advanced ML is disabled")
    
    try:
        frameworks = service.get_framework_info()
        return {
            "frameworks": frameworks,
            "supported_tasks": [
                "text_classification",
                "document_similarity",
                "sentiment_analysis",
                "named_entity_recognition"
            ]
        }
    except Exception as e:
        logger.error(f"Error getting ML frameworks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ml/models")
async def create_ml_model(
    request: MLModelRequest,
    service: AdvancedMLService = Depends(get_advanced_ml_service)
):
    """Create a new ML model"""
    if not settings.enable_advanced_ml:
        raise HTTPException(status_code=403, detail="Advanced ML is disabled")
    
    try:
        model = service.create_model(
            model_id=request.model_id,
            framework=request.framework,
            task_type=request.task_type,
            **request.config or {}
        )
        
        return {
            "model_id": model.model_id,
            "framework": request.framework,
            "task_type": model.task_type,
            "status": "created"
        }
    except Exception as e:
        logger.error(f"Error creating ML model: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ml/models")
async def list_ml_models(
    service: AdvancedMLService = Depends(get_advanced_ml_service)
):
    """List all ML models"""
    if not settings.enable_advanced_ml:
        raise HTTPException(status_code=403, detail="Advanced ML is disabled")
    
    try:
        models = service.list_models()
        model_info = []
        
        for model_id in models:
            info = service.get_model_info(model_id)
            model_info.append(info)
        
        return {"models": model_info}
    except Exception as e:
        logger.error(f"Error listing ML models: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ml/models/{model_id}/train")
async def train_ml_model(
    model_id: str,
    request: MLTrainingRequest,
    background_tasks: BackgroundTasks,
    service: AdvancedMLService = Depends(get_advanced_ml_service)
):
    """Train an ML model"""
    if not settings.enable_advanced_ml:
        raise HTTPException(status_code=403, detail="Advanced ML is disabled")
    
    try:
        # Start training in background
        background_tasks.add_task(
            service.train_model,
            model_id,
            request.training_data,
            request.labels,
            **request.training_config or {}
        )
        
        return {
            "model_id": model_id,
            "status": "training_started",
            "message": "Training started in background"
        }
    except Exception as e:
        logger.error(f"Error training ML model: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/capabilities")
async def get_advanced_capabilities():
    """Get information about advanced AI/ML capabilities"""
    return {
        "fine_tuning": {
            "enabled": settings.enable_fine_tuning,
            "supported_models": ["gpt-3.5-turbo", "gpt-4"] if settings.enable_fine_tuning else [],
            "description": "Fine-tune models on custom data for domain-specific performance"
        },
        "multiple_llm_support": {
            "enabled": True,
            "providers": LLMFactory.list_providers(),
            "description": "Support for multiple LLM providers including OpenAI, Anthropic, and Google"
        },
        "ai_agents": {
            "enabled": settings.enable_ai_agents,
            "agent_types": ["research", "analysis", "writing", "workflow"] if settings.enable_ai_agents else [],
            "description": "Autonomous AI agents for specialized tasks and workflows"
        },
        "advanced_ml": {
            "enabled": settings.enable_advanced_ml,
            "frameworks": ["tensorflow", "pytorch", "sklearn"] if settings.enable_advanced_ml else [],
            "description": "Advanced ML capabilities with TensorFlow, PyTorch, and scikit-learn"
        }
    }