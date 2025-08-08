import logging
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import openai
from dataclasses import dataclass

from config import settings

logger = logging.getLogger(__name__)

@dataclass
class FineTuningJob:
    """Data class for fine-tuning job information"""
    job_id: str
    model: str
    status: str
    created_at: datetime
    training_file: str
    validation_file: Optional[str] = None
    fine_tuned_model: Optional[str] = None
    hyperparameters: Optional[Dict[str, Any]] = None

class FineTuningService:
    """Service for fine-tuning language models"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.openai_api_key)
        self.jobs_file = os.path.join(settings.document_store_path, 'fine_tuning_jobs.json')
        self.training_data_dir = os.path.join(settings.document_store_path, 'training_data')
        os.makedirs(self.training_data_dir, exist_ok=True)
    
    def prepare_training_data(self, conversations: List[Dict[str, Any]], output_file: str) -> str:
        """Prepare training data in JSONL format for fine-tuning"""
        training_data = []
        
        for conv in conversations:
            # Convert conversation to OpenAI fine-tuning format
            messages = [
                {"role": "system", "content": "You are a helpful assistant that answers questions based on provided context."},
                {"role": "user", "content": conv.get('question', '')},
                {"role": "assistant", "content": conv.get('answer', '')}
            ]
            training_data.append({"messages": messages})
        
        # Save training data
        file_path = os.path.join(self.training_data_dir, output_file)
        with open(file_path, 'w', encoding='utf-8') as f:
            for item in training_data:
                f.write(json.dumps(item) + '\n')
        
        logger.info(f"Prepared {len(training_data)} training examples in {file_path}")
        return file_path
    
    def upload_training_file(self, file_path: str) -> str:
        """Upload training file to OpenAI"""
        try:
            with open(file_path, 'rb') as f:
                response = self.client.files.create(
                    file=f,
                    purpose='fine-tune'
                )
            
            file_id = response.id
            logger.info(f"Uploaded training file: {file_id}")
            return file_id
        
        except Exception as e:
            logger.error(f"Error uploading training file: {str(e)}")
            raise
    
    def create_fine_tuning_job(
        self,
        training_file_id: str,
        model: str = "gpt-3.5-turbo",
        validation_file_id: Optional[str] = None,
        hyperparameters: Optional[Dict[str, Any]] = None
    ) -> FineTuningJob:
        """Create a fine-tuning job"""
        try:
            # Prepare hyperparameters
            if hyperparameters is None:
                hyperparameters = {
                    "n_epochs": 3,
                    "batch_size": "auto",
                    "learning_rate_multiplier": "auto"
                }
            
            # Create fine-tuning job
            job_params = {
                "training_file": training_file_id,
                "model": model,
                "hyperparameters": hyperparameters
            }
            
            if validation_file_id:
                job_params["validation_file"] = validation_file_id
            
            response = self.client.fine_tuning.jobs.create(**job_params)
            
            # Create job object
            job = FineTuningJob(
                job_id=response.id,
                model=model,
                status=response.status,
                created_at=datetime.fromtimestamp(response.created_at),
                training_file=training_file_id,
                validation_file=validation_file_id,
                hyperparameters=hyperparameters
            )
            
            # Save job information
            self._save_job(job)
            
            logger.info(f"Created fine-tuning job: {job.job_id}")
            return job
        
        except Exception as e:
            logger.error(f"Error creating fine-tuning job: {str(e)}")
            raise
    
    def get_job_status(self, job_id: str) -> FineTuningJob:
        """Get the status of a fine-tuning job"""
        try:
            response = self.client.fine_tuning.jobs.retrieve(job_id)
            
            job = FineTuningJob(
                job_id=response.id,
                model=response.model,
                status=response.status,
                created_at=datetime.fromtimestamp(response.created_at),
                training_file=response.training_file,
                validation_file=getattr(response, 'validation_file', None),
                fine_tuned_model=getattr(response, 'fine_tuned_model', None),
                hyperparameters=getattr(response, 'hyperparameters', None)
            )
            
            # Update saved job information
            self._save_job(job)
            
            return job
        
        except Exception as e:
            logger.error(f"Error getting job status: {str(e)}")
            raise
    
    def list_jobs(self) -> List[FineTuningJob]:
        """List all fine-tuning jobs"""
        try:
            response = self.client.fine_tuning.jobs.list()
            jobs = []
            
            for job_data in response.data:
                job = FineTuningJob(
                    job_id=job_data.id,
                    model=job_data.model,
                    status=job_data.status,
                    created_at=datetime.fromtimestamp(job_data.created_at),
                    training_file=job_data.training_file,
                    validation_file=getattr(job_data, 'validation_file', None),
                    fine_tuned_model=getattr(job_data, 'fine_tuned_model', None),
                    hyperparameters=getattr(job_data, 'hyperparameters', None)
                )
                jobs.append(job)
            
            return jobs
        
        except Exception as e:
            logger.error(f"Error listing jobs: {str(e)}")
            raise
    
    def cancel_job(self, job_id: str) -> bool:
        """Cancel a fine-tuning job"""
        try:
            self.client.fine_tuning.jobs.cancel(job_id)
            logger.info(f"Cancelled fine-tuning job: {job_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error cancelling job: {str(e)}")
            return False
    
    def delete_fine_tuned_model(self, model_id: str) -> bool:
        """Delete a fine-tuned model"""
        try:
            self.client.models.delete(model_id)
            logger.info(f"Deleted fine-tuned model: {model_id}")
            return True
        
        except Exception as e:
            logger.error(f"Error deleting model: {str(e)}")
            return False
    
    def _save_job(self, job: FineTuningJob):
        """Save job information to local storage"""
        try:
            # Load existing jobs
            jobs = []
            if os.path.exists(self.jobs_file):
                with open(self.jobs_file, 'r', encoding='utf-8') as f:
                    jobs_data = json.load(f)
                    jobs = [FineTuningJob(**job_data) for job_data in jobs_data]
            
            # Update or add job
            job_found = False
            for i, existing_job in enumerate(jobs):
                if existing_job.job_id == job.job_id:
                    jobs[i] = job
                    job_found = True
                    break
            
            if not job_found:
                jobs.append(job)
            
            # Save jobs
            jobs_data = []
            for j in jobs:
                job_dict = {
                    'job_id': j.job_id,
                    'model': j.model,
                    'status': j.status,
                    'created_at': j.created_at.isoformat(),
                    'training_file': j.training_file,
                    'validation_file': j.validation_file,
                    'fine_tuned_model': j.fine_tuned_model,
                    'hyperparameters': j.hyperparameters
                }
                jobs_data.append(job_dict)
            
            with open(self.jobs_file, 'w', encoding='utf-8') as f:
                json.dump(jobs_data, f, indent=2)
        
        except Exception as e:
            logger.error(f"Error saving job information: {str(e)}")
    
    def get_training_data_from_conversations(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Extract training data from existing conversations"""
        # This would typically connect to your conversation database
        # For now, return sample data
        sample_data = [
            {
                "question": "What is the main topic of this document?",
                "answer": "Based on the provided context, this document appears to be about..."
            },
            {
                "question": "Can you summarize the key points?",
                "answer": "The key points from the document include..."
            }
        ]
        
        logger.info(f"Retrieved {len(sample_data)} conversation examples for training")
        return sample_data[:limit]