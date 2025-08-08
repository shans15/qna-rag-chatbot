import logging
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple, Union
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
import pickle
import joblib
import os

# TensorFlow/Keras imports
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers, models, optimizers, callbacks
    from tensorflow.keras.preprocessing.text import Tokenizer
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logger.warning("TensorFlow not available. Install with: pip install tensorflow")

# PyTorch imports
try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    from torch.utils.data import Dataset, DataLoader
    from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    logger.warning("PyTorch not available. Install with: pip install torch transformers")

# Scikit-learn imports
try:
    from sklearn.model_selection import train_test_split, cross_val_score
    from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logger.warning("Scikit-learn not available. Install with: pip install scikit-learn")

from config import settings

logger = logging.getLogger(__name__)

@dataclass
class MLModel:
    """Data class for ML model information"""
    model_id: str
    model_type: str
    framework: str
    task_type: str
    created_at: datetime
    accuracy: Optional[float] = None
    model_path: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class BaseMLModel(ABC):
    """Abstract base class for ML models"""
    
    def __init__(self, model_id: str, task_type: str):
        self.model_id = model_id
        self.task_type = task_type
        self.model = None
        self.is_trained = False
        self.metadata = {}
    
    @abstractmethod
    def train(self, X_train: Any, y_train: Any, **kwargs) -> Dict[str, Any]:
        """Train the model"""
        pass
    
    @abstractmethod
    def predict(self, X: Any) -> Any:
        """Make predictions"""
        pass
    
    @abstractmethod
    def evaluate(self, X_test: Any, y_test: Any) -> Dict[str, Any]:
        """Evaluate the model"""
        pass
    
    @abstractmethod
    def save_model(self, path: str) -> bool:
        """Save the model"""
        pass
    
    @abstractmethod
    def load_model(self, path: str) -> bool:
        """Load the model"""
        pass

class TensorFlowModel(BaseMLModel):
    """TensorFlow/Keras model wrapper"""
    
    def __init__(self, model_id: str, task_type: str, model_architecture: str = 'sequential'):
        super().__init__(model_id, task_type)
        self.model_architecture = model_architecture
        self.tokenizer = None
        self.max_length = 512
    
    def create_text_classification_model(self, vocab_size: int, embedding_dim: int = 128, max_length: int = 512):
        """Create a text classification model"""
        if not TENSORFLOW_AVAILABLE:
            raise ImportError("TensorFlow not available")
        
        self.max_length = max_length
        
        model = models.Sequential([
            layers.Embedding(vocab_size, embedding_dim, input_length=max_length),
            layers.LSTM(64, dropout=0.5, recurrent_dropout=0.5),
            layers.Dense(32, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(1, activation='sigmoid')
        ])
        
        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        return model
    
    def create_document_similarity_model(self, input_dim: int):
        """Create a document similarity model"""
        if not TENSORFLOW_AVAILABLE:
            raise ImportError("TensorFlow not available")
        
        # Siamese network for document similarity
        input_layer = layers.Input(shape=(input_dim,))
        
        # Shared layers
        shared_dense = models.Sequential([
            layers.Dense(256, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(128, activation='relu'),
            layers.Dropout(0.3),
            layers.Dense(64, activation='relu')
        ])
        
        # Twin networks
        encoded_l = shared_dense(input_layer)
        encoded_r = shared_dense(input_layer)
        
        # Compute similarity
        similarity = layers.Dot(axes=1, normalize=True)([encoded_l, encoded_r])
        
        model = models.Model(inputs=[input_layer, input_layer], outputs=similarity)
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        
        self.model = model
        return model
    
    def train(self, X_train: Any, y_train: Any, **kwargs) -> Dict[str, Any]:
        """Train the TensorFlow model"""
        if not TENSORFLOW_AVAILABLE or self.model is None:
            raise ValueError("TensorFlow not available or model not created")
        
        # Prepare callbacks
        callback_list = [
            callbacks.EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True),
            callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=3)
        ]
        
        # Train the model
        history = self.model.fit(
            X_train, y_train,
            epochs=kwargs.get('epochs', 50),
            batch_size=kwargs.get('batch_size', 32),
            validation_split=kwargs.get('validation_split', 0.2),
            callbacks=callback_list,
            verbose=1
        )
        
        self.is_trained = True
        self.metadata['training_history'] = history.history
        
        return {
            'success': True,
            'history': history.history,
            'final_loss': history.history['loss'][-1],
            'final_accuracy': history.history.get('accuracy', [0])[-1]
        }
    
    def predict(self, X: Any) -> Any:
        """Make predictions"""
        if not self.is_trained or self.model is None:
            raise ValueError("Model not trained")
        
        return self.model.predict(X)
    
    def evaluate(self, X_test: Any, y_test: Any) -> Dict[str, Any]:
        """Evaluate the model"""
        if not self.is_trained or self.model is None:
            raise ValueError("Model not trained")
        
        loss, accuracy = self.model.evaluate(X_test, y_test, verbose=0)
        
        return {
            'loss': loss,
            'accuracy': accuracy
        }
    
    def save_model(self, path: str) -> bool:
        """Save the TensorFlow model"""
        try:
            if self.model is not None:
                self.model.save(path)
                
                # Save tokenizer if available
                if self.tokenizer is not None:
                    tokenizer_path = path.replace('.h5', '_tokenizer.pkl')
                    with open(tokenizer_path, 'wb') as f:
                        pickle.dump(self.tokenizer, f)
                
                return True
            return False
        except Exception as e:
            logger.error(f"Error saving TensorFlow model: {str(e)}")
            return False
    
    def load_model(self, path: str) -> bool:
        """Load the TensorFlow model"""
        try:
            if TENSORFLOW_AVAILABLE:
                self.model = keras.models.load_model(path)
                
                # Load tokenizer if available
                tokenizer_path = path.replace('.h5', '_tokenizer.pkl')
                if os.path.exists(tokenizer_path):
                    with open(tokenizer_path, 'rb') as f:
                        self.tokenizer = pickle.load(f)
                
                self.is_trained = True
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading TensorFlow model: {str(e)}")
            return False

class PyTorchModel(BaseMLModel):
    """PyTorch model wrapper"""
    
    def __init__(self, model_id: str, task_type: str):
        super().__init__(model_id, task_type)
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.tokenizer = None
    
    def create_transformer_model(self, model_name: str = 'bert-base-uncased', num_labels: int = 2):
        """Create a transformer-based model"""
        if not PYTORCH_AVAILABLE:
            raise ImportError("PyTorch not available")
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            model_name,
            num_labels=num_labels
        ).to(self.device)
        
        return self.model
    
    def train(self, X_train: Any, y_train: Any, **kwargs) -> Dict[str, Any]:
        """Train the PyTorch model"""
        if not PYTORCH_AVAILABLE or self.model is None:
            raise ValueError("PyTorch not available or model not created")
        
        # Prepare data
        train_dataset = self._prepare_dataset(X_train, y_train)
        train_loader = DataLoader(train_dataset, batch_size=kwargs.get('batch_size', 16), shuffle=True)
        
        # Setup optimizer and loss
        optimizer = optim.AdamW(self.model.parameters(), lr=kwargs.get('learning_rate', 2e-5))
        criterion = nn.CrossEntropyLoss()
        
        # Training loop
        self.model.train()
        total_loss = 0
        
        for epoch in range(kwargs.get('epochs', 3)):
            epoch_loss = 0
            for batch in train_loader:
                optimizer.zero_grad()
                
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['labels'].to(self.device)
                
                outputs = self.model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
                loss = outputs.loss
                
                loss.backward()
                optimizer.step()
                
                epoch_loss += loss.item()
            
            total_loss += epoch_loss
            logger.info(f"Epoch {epoch + 1}/{kwargs.get('epochs', 3)}, Loss: {epoch_loss / len(train_loader)}")
        
        self.is_trained = True
        
        return {
            'success': True,
            'total_loss': total_loss,
            'average_loss': total_loss / kwargs.get('epochs', 3)
        }
    
    def predict(self, X: Any) -> Any:
        """Make predictions"""
        if not self.is_trained or self.model is None:
            raise ValueError("Model not trained")
        
        self.model.eval()
        predictions = []
        
        with torch.no_grad():
            for text in X:
                inputs = self.tokenizer(text, return_tensors='pt', truncation=True, padding=True, max_length=512)
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
                
                outputs = self.model(**inputs)
                prediction = torch.nn.functional.softmax(outputs.logits, dim=-1)
                predictions.append(prediction.cpu().numpy())
        
        return np.array(predictions)
    
    def evaluate(self, X_test: Any, y_test: Any) -> Dict[str, Any]:
        """Evaluate the model"""
        predictions = self.predict(X_test)
        predicted_labels = np.argmax(predictions, axis=1)
        
        accuracy = accuracy_score(y_test, predicted_labels)
        
        return {
            'accuracy': accuracy,
            'classification_report': classification_report(y_test, predicted_labels)
        }
    
    def save_model(self, path: str) -> bool:
        """Save the PyTorch model"""
        try:
            if self.model is not None:
                torch.save({
                    'model_state_dict': self.model.state_dict(),
                    'metadata': self.metadata
                }, path)
                
                # Save tokenizer
                if self.tokenizer is not None:
                    tokenizer_path = path.replace('.pt', '_tokenizer')
                    self.tokenizer.save_pretrained(tokenizer_path)
                
                return True
            return False
        except Exception as e:
            logger.error(f"Error saving PyTorch model: {str(e)}")
            return False
    
    def load_model(self, path: str) -> bool:
        """Load the PyTorch model"""
        try:
            if PYTORCH_AVAILABLE:
                checkpoint = torch.load(path, map_location=self.device)
                self.model.load_state_dict(checkpoint['model_state_dict'])
                self.metadata = checkpoint.get('metadata', {})
                
                # Load tokenizer
                tokenizer_path = path.replace('.pt', '_tokenizer')
                if os.path.exists(tokenizer_path):
                    self.tokenizer = AutoTokenizer.from_pretrained(tokenizer_path)
                
                self.is_trained = True
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading PyTorch model: {str(e)}")
            return False
    
    def _prepare_dataset(self, X: List[str], y: List[int]):
        """Prepare dataset for training"""
        class TextDataset(Dataset):
            def __init__(self, texts, labels, tokenizer, max_length=512):
                self.texts = texts
                self.labels = labels
                self.tokenizer = tokenizer
                self.max_length = max_length
            
            def __len__(self):
                return len(self.texts)
            
            def __getitem__(self, idx):
                text = str(self.texts[idx])
                label = self.labels[idx]
                
                encoding = self.tokenizer(
                    text,
                    truncation=True,
                    padding='max_length',
                    max_length=self.max_length,
                    return_tensors='pt'
                )
                
                return {
                    'input_ids': encoding['input_ids'].flatten(),
                    'attention_mask': encoding['attention_mask'].flatten(),
                    'labels': torch.tensor(label, dtype=torch.long)
                }
        
        return TextDataset(X, y, self.tokenizer)

class AdvancedMLService:
    """Service for advanced machine learning capabilities"""
    
    def __init__(self):
        self.models = {}
        self.models_dir = os.path.join(settings.document_store_path, 'ml_models')
        os.makedirs(self.models_dir, exist_ok=True)
    
    def create_model(
        self,
        model_id: str,
        framework: str,
        task_type: str,
        **kwargs
    ) -> BaseMLModel:
        """Create a new ML model"""
        if framework == 'tensorflow':
            if not TENSORFLOW_AVAILABLE:
                raise ImportError("TensorFlow not available")
            model = TensorFlowModel(model_id, task_type)
        elif framework == 'pytorch':
            if not PYTORCH_AVAILABLE:
                raise ImportError("PyTorch not available")
            model = PyTorchModel(model_id, task_type)
        else:
            raise ValueError(f"Unsupported framework: {framework}")
        
        self.models[model_id] = model
        logger.info(f"Created {framework} model: {model_id}")
        
        return model
    
    def train_model(
        self,
        model_id: str,
        X_train: Any,
        y_train: Any,
        **kwargs
    ) -> Dict[str, Any]:
        """Train a model"""
        if model_id not in self.models:
            raise ValueError(f"Model not found: {model_id}")
        
        model = self.models[model_id]
        result = model.train(X_train, y_train, **kwargs)
        
        # Save model after training
        model_path = os.path.join(self.models_dir, f"{model_id}.model")
        model.save_model(model_path)
        
        return result
    
    def predict(self, model_id: str, X: Any) -> Any:
        """Make predictions with a model"""
        if model_id not in self.models:
            raise ValueError(f"Model not found: {model_id}")
        
        return self.models[model_id].predict(X)
    
    def evaluate_model(
        self,
        model_id: str,
        X_test: Any,
        y_test: Any
    ) -> Dict[str, Any]:
        """Evaluate a model"""
        if model_id not in self.models:
            raise ValueError(f"Model not found: {model_id}")
        
        return self.models[model_id].evaluate(X_test, y_test)
    
    def list_models(self) -> List[str]:
        """List all available models"""
        return list(self.models.keys())
    
    def get_model_info(self, model_id: str) -> Dict[str, Any]:
        """Get model information"""
        if model_id not in self.models:
            raise ValueError(f"Model not found: {model_id}")
        
        model = self.models[model_id]
        return {
            'model_id': model.model_id,
            'task_type': model.task_type,
            'is_trained': model.is_trained,
            'metadata': model.metadata
        }
    
    def delete_model(self, model_id: str) -> bool:
        """Delete a model"""
        if model_id in self.models:
            del self.models[model_id]
            
            # Remove model file
            model_path = os.path.join(self.models_dir, f"{model_id}.model")
            if os.path.exists(model_path):
                os.remove(model_path)
            
            logger.info(f"Deleted model: {model_id}")
            return True
        
        return False
    
    def get_framework_info(self) -> Dict[str, bool]:
        """Get information about available ML frameworks"""
        return {
            'tensorflow': TENSORFLOW_AVAILABLE,
            'pytorch': PYTORCH_AVAILABLE,
            'sklearn': SKLEARN_AVAILABLE
        }