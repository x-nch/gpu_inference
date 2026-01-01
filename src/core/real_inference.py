"""
Real Inference Engine using llama-cpp-python

This module provides real text generation capabilities by integrating
our RealGGUFModel with the existing inference interface.
"""
import os
import sys
from typing import Dict, Any, List, Optional, Union, Iterator
import time

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.real_gguf_model import RealGGUFModel, RealModelLoader
from monitoring.logger import get_logger

class RealInferenceEngine:
    """Real inference engine using llama-cpp-python models"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize real inference engine"""
        self.logger = get_logger("real_inference", "inference")
        self.config = config or {}
        
        # Model configuration optimized for GTX 1650
        self.model_config = {
            "n_ctx": 2048,
            "n_gpu_layers": -1,  # All layers on GPU
            "n_threads": 4,
            "temperature": 0.7,
            "top_p": 0.9,
            "top_k": 40,
            "repeat_penalty": 1.1,
            "verbose": False,
            "use_mlock": False,
            "use_mmap": True,
            "embedding": False,
        }
        
        # Override with user config
        self.model_config.update(self.config.get("model", {}))
        
        # Initialize model loader
        self.model_loader = RealModelLoader(self.model_config)
        self.current_model: Optional[RealGGUFModel] = None
        
        # Inference configuration
        self.inference_config = {
            "max_tokens": 512,
            "temperature": 0.7,
            "top_p": 0.9,
            "top_k": 40,
            "stop_sequences": ["\n\n", "def ", "class ", "import "],
        }
        self.inference_config.update(self.config.get("inference", {}))
        
        self.logger.info("Real Inference Engine initialized")
    
    def load_model(self, model_path: Optional[str] = None) -> bool:
        """Load model for inference"""
        try:
            success = self.model_loader.load_model(model_path)
            
            if success:
                self.current_model = self.model_loader.get_model()
                model_info = self.model_loader.get_model_info()
                
                self.logger.info(f"Model loaded: {model_info.get('file_size_mb', 0):.1f}MB")
                self.logger.info(f"GPU layers: {model_info.get('gpu_layers', 'unknown')}")
                
                return True
            else:
                self.logger.error("Failed to load model")
                return False
                
        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            return False
    
    def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """Generate text from prompt"""
        if not self.current_model or not self.current_model.is_loaded():
            return {
                "error": "Model not loaded",
                "text": "",
                "tokens_generated": 0,
                "inference_time": 0
            }
        
        try:
            # Merge inference parameters
            params = {
                "max_tokens": self.inference_config["max_tokens"],
                "temperature": kwargs.get("temperature", self.inference_config["temperature"]),
                "top_p": kwargs.get("top_p", self.inference_config["top_p"]),
                "top_k": kwargs.get("top_k", self.inference_config["top_k"]),
                "stop": kwargs.get("stop", self.inference_config["stop_sequences"]),
                **{k: v for k, v in kwargs.items() if k not in ["temperature", "top_p", "top_k", "stop"]}
            }
            
            # Generate using real model
            start_time = time.time()
            result = self.current_model.generate(prompt, **params)
            total_time = time.time() - start_time
            
            # Format result for API compatibility
            return {
                "text": result.get("text", ""),
                "prompt": prompt,
                "full_text": result.get("full_text", prompt + result.get("text", "")),
                "tokens_generated": result.get("tokens_generated", 0),
                "inference_time": result.get("inference_time", total_time),
                "tokens_per_second": result.get("tokens_per_second", 0),
                "model_info": {
                    "model_type": "real_gguf",
                    "library": "llama-cpp-python",
                    "gpu_layers": self.model_config.get("n_gpu_layers", 0)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Generation failed: {e}")
            return {
                "error": str(e),
                "text": "",
                "tokens_generated": 0,
                "inference_time": 0
            }
    
    def generate_stream(self, prompt: str, **kwargs) -> Iterator[Dict[str, Any]]:
        """Generate text with streaming"""
        if not self.current_model or not self.current_model.is_loaded():
            yield {
                "error": "Model not loaded",
                "text": "",
                "tokens_generated": 0,
                "inference_time": 0
            }
            return
        
        try:
            # Merge inference parameters
            params = {
                "max_tokens": self.inference_config["max_tokens"],
                "temperature": kwargs.get("temperature", self.inference_config["temperature"]),
                "top_p": kwargs.get("top_p", self.inference_config["top_p"]),
                "top_k": kwargs.get("top_k", self.inference_config["top_k"]),
                "stop": kwargs.get("stop", self.inference_config["stop_sequences"]),
                **{k: v for k, v in kwargs.items() if k not in ["temperature", "top_p", "top_k", "stop"]}
            }
            
            start_time = time.time()
            accumulated_text = ""
            
            # Stream from real model
            for chunk in self.current_model.generate_stream(prompt, **params):
                if "error" in chunk:
                    yield chunk
                    return
                
                chunk_text = chunk.get("text", "")
                accumulated_text += chunk_text
                
                yield {
                    "text": chunk_text,
                    "accumulated_text": accumulated_text,
                    "full_text": prompt + accumulated_text,
                    "tokens_generated": chunk.get("tokens_generated", 0),
                    "inference_time": chunk.get("inference_time", time.time() - start_time),
                    "tokens_per_second": chunk.get("tokens_generated", 0) / max(chunk.get("inference_time", 1), 0.001),
                    "model_info": {
                        "model_type": "real_gguf",
                        "library": "llama-cpp-python",
                        "gpu_layers": self.model_config.get("n_gpu_layers", 0)
                    }
                }
                
        except Exception as e:
            self.logger.error(f"Stream generation failed: {e}")
            yield {
                "error": str(e),
                "text": "",
                "tokens_generated": 0,
                "inference_time": 0
            }
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get current model information"""
        if not self.current_model:
            return {"error": "No model loaded"}
        
        try:
            info = self.model_loader.get_model_info()
            info.update({
                "inference_engine": "RealInferenceEngine",
                "inference_config": self.inference_config,
                "model_config": self.model_config,
                "is_loaded": self.current_model.is_loaded()
            })
            
            return info
            
        except Exception as e:
            return {"error": str(e)}
    
    def is_model_loaded(self) -> bool:
        """Check if model is loaded and ready"""
        return self.current_model is not None and self.current_model.is_loaded()
    
    def unload_model(self):
        """Unload current model"""
        try:
            if self.model_loader:
                self.model_loader.unload_model()
            self.current_model = None
            self.logger.info("Model unloaded")
        except Exception as e:
            self.logger.error(f"Error unloading model: {e}")
    
    def get_engine_info(self) -> Dict[str, Any]:
        """Get engine information"""
        return {
            "engine_type": "RealInferenceEngine",
            "library": "llama-cpp-python",
            "model_loaded": self.is_model_loaded(),
            "model_config": self.model_config,
            "inference_config": self.inference_config,
            "capabilities": [
                "text_generation",
                "streaming_generation",
                "gpu_acceleration",
                "real_gguf_support"
            ]
        }