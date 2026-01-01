"""
Model loader for GGUF models

Handles loading and basic management of GGUF models for Phase 1.
"""
from pathlib import Path
from typing import Optional, Dict, Any
import time

from ..monitoring.logger import get_logger
from ..gguf.reader import GGUFReader
from ..gguf.tokenizer import GGUFTokenizer

class GGUFModel:
    """Container for loaded GGUF model"""
    
    def __init__(self, file_path: str):
        """Initialize model container"""
        self.file_path = Path(file_path)
        self.reader: Optional[GGUFReader] = None
        self.tokenizer: Optional[GGUFTokenizer] = None
        self.metadata: Dict[str, Any] = {}
        self.loaded = False
        self.load_time = 0
        self.logger = get_logger("model_loader", "inference")
    
    def load(self) -> bool:
        """Load the model"""
        start_time = time.time()
        
        try:
            self.logger.info(f"Loading GGUF model: {self.file_path}")
            
            # Open and read GGUF file
            try:
                reader = GGUFReader(self.file_path)
                reader.open()
                
                # Validate file
                if not reader.validate():
                    self.logger.error("Invalid GGUF file")
                    return False
                
                # Get metadata
                self.metadata = reader.metadata.copy()
                self.logger.info(f"Model metadata loaded: {reader.get_model_info()}")
                
                # Initialize tokenizer
                self.tokenizer = GGUFTokenizer()
                self.tokenizer.load_from_gguf_metadata(self.metadata)
                
                if not self.tokenizer.validate():
                    self.logger.error("Failed to initialize tokenizer")
                    return False
                
                self.logger.info(f"Tokenizer loaded: {self.tokenizer.get_info()}")
                
                # Store reader reference
                self.model_info = reader.get_model_info()
                reader.close()
                
            except Exception as e:
                self.logger.error(f"Error reading GGUF file: {e}")
                return False
            
            self.load_time = time.time() - start_time
            self.loaded = True
            
            self.logger.info(f"Model loaded successfully in {self.load_time:.2f}s")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            return False
    
    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.loaded
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        if not self.loaded:
            return {"error": "Model not loaded"}
        
        info = self.model_info.copy()
        info.update({
            'load_time': self.load_time,
            'file_path': str(self.file_path),
            'tokenizer_info': self.tokenizer.get_info() if self.tokenizer else None
        })
        
        return info
    
    def get_metadata(self, key: str, default: Any = None) -> Any:
        """Get metadata value"""
        return self.metadata.get(key, default)
    
    def encode(self, text: str) -> list:
        """Encode text to tokens"""
        if not self.loaded or not self.tokenizer:
            return []
        return self.tokenizer.encode(text)
    
    def decode(self, tokens: list) -> str:
        """Decode tokens to text"""
        if not self.loaded or not self.tokenizer:
            return ""
        return self.tokenizer.decode(tokens)
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate tokens for text"""
        if not self.loaded or not self.tokenizer:
            return max(1, len(text) // 4)  # Fallback
        return self.tokenizer.estimate_tokens(text)

class ModelLoader:
    """Manager for loading GGUF models"""
    
    def __init__(self):
        """Initialize model loader"""
        self.loaded_models: Dict[str, GGUFModel] = {}
        self.logger = get_logger("model_loader", "inference")
    
    def load_model(self, model_path: str, model_name: Optional[str] = None) -> Optional[GGUFModel]:
        """Load a model and return handle"""
        model_path_obj = Path(model_path)
        
        if not model_path_obj.exists():
            self.logger.error(f"Model file not found: {model_path}")
            return None
        
        # Use filename as model name if not provided
        if not model_name:
            model_name = model_path_obj.stem
        
        # Check if already loaded
        if model_name in self.loaded_models:
            self.logger.info(f"Model {model_name} already loaded")
            return self.loaded_models[model_name]
        
        # Create and load model
        model = GGUFModel(model_path)
        if model.load():
            self.loaded_models[model_name] = model
            self.logger.info(f"Model {model_name} loaded successfully")
            return model
        else:
            self.logger.error(f"Failed to load model: {model_name}")
            return None
    
    def unload_model(self, model_name: str) -> bool:
        """Unload a model"""
        if model_name in self.loaded_models:
            del self.loaded_models[model_name]
            self.logger.info(f"Model {model_name} unloaded")
            return True
        return False
    
    def get_model(self, model_name: str) -> Optional[GGUFModel]:
        """Get loaded model by name"""
        return self.loaded_models.get(model_name)
    
    def list_loaded_models(self) -> Dict[str, Dict[str, Any]]:
        """List all loaded models"""
        result = {}
        for name, model in self.loaded_models.items():
            result[name] = model.get_model_info()
        return result
    
    def validate_model_file(self, model_path: str) -> bool:
        """Validate GGUF model file without loading"""
        try:
            with GGUFReader(model_path) as reader:
                return reader.validate()
        except Exception as e:
            self.logger.error(f"Model validation failed: {e}")
            return False
    
    def cleanup(self) -> None:
        """Clean up all loaded models"""
        self.loaded_models.clear()
        self.logger.info("All models unloaded")