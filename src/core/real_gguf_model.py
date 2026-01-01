"""
Real GGUF Model Integration using llama-cpp-python

This module provides real model loading and inference capabilities
by integrating llama-cpp-python with our existing architecture.
"""
import os
import sys
from typing import Dict, Any, List, Optional, Union
import time

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from monitoring.logger import get_logger

try:
    from llama_cpp import Llama
    LLAMA_CPP_AVAILABLE = True
except ImportError:
    LLAMA_CPP_AVAILABLE = False

class RealGGUFModel:
    """Real GGUF model using llama-cpp-python"""
    
    def __init__(self, model_path: str, config: Optional[Dict[str, Any]] = None):
        """Initialize real GGUF model"""
        self.logger = get_logger("real_gguf_model", "inference")
        
        if not LLAMA_CPP_AVAILABLE:
            raise ImportError("llama-cpp-python not installed. Run: pip install llama-cpp-python")
        
        self.model_path = model_path
        self.config = config or {}
        self.llm: Optional[Llama] = None
        self.loaded = False
        
        # Default configuration optimized for GTX 1650
        self.default_config = {
            "n_ctx": 2048,  # Context length
            "n_gpu_layers": -1,  # All layers on GPU
            "n_threads": 4,  # CPU threads
            "temperature": 0.7,
            "top_p": 0.9,
            "top_k": 40,
            "repeat_penalty": 1.1,
            "verbose": False,
            "use_mlock": False,
            "use_mmap": True,
            "embedding": False,
        }
        
        # Merge user config with defaults
        self.config = {**self.default_config, **self.config}
        
    def load(self) -> bool:
        """Load the model"""
        try:
            if not os.path.exists(self.model_path):
                self.logger.error(f"Model file not found: {self.model_path}")
                return False
            
            self.logger.info(f"Loading model: {os.path.basename(self.model_path)}")
            self.logger.info(f"Config: GPU layers={self.config['n_gpu_layers']}, Context={self.config['n_ctx']}")
            
            start_time = time.time()
            
            self.llm = Llama(
                model_path=self.model_path,
                n_ctx=self.config["n_ctx"],
                n_gpu_layers=self.config["n_gpu_layers"],
                n_threads=self.config["n_threads"],
                verbose=self.config["verbose"],
                use_mlock=self.config["use_mlock"],
                use_mmap=self.config["use_mmap"],
                embedding=self.config["embedding"]
            )
            
            load_time = time.time() - start_time
            
            self.loaded = True
            self.logger.info(f"Model loaded in {load_time:.2f}s")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            return False
    
    def generate(self, prompt: str, max_tokens: int = 50, **kwargs) -> Dict[str, Any]:
        """Generate text from prompt"""
        if not self.loaded or not self.llm:
            return {"error": "Model not loaded"}
        
        try:
            # Merge generation parameters
            gen_params = {
                "max_tokens": max_tokens,
                "temperature": self.config.get("temperature", 0.7),
                "top_p": self.config.get("top_p", 0.9),
                "top_k": self.config.get("top_k", 40),
                "repeat_penalty": self.config.get("repeat_penalty", 1.1),
                "stop": ["\n\n", "def ", "class ", "import "],
                **kwargs
            }
            
            start_time = time.time()
            
            output = self.llm(prompt, **gen_params)
            
            inference_time = time.time() - start_time
            
            # Extract generated text
            generated_text = output["choices"][0]["text"]
            total_tokens = output.get("usage", {}).get("total_tokens", len(generated_text.split()))
            
            return {
                "text": generated_text,
                "prompt": prompt,
                "full_text": prompt + generated_text,
                "tokens_generated": total_tokens,
                "inference_time": inference_time,
                "tokens_per_second": total_tokens / inference_time if inference_time > 0 else 0,
                "model_config": self.config
            }
            
        except Exception as e:
            self.logger.error(f"Generation failed: {e}")
            return {"error": str(e)}
    
    def generate_stream(self, prompt: str, max_tokens: int = 50, **kwargs):
        """Generate text with streaming"""
        if not self.loaded or not self.llm:
            yield {"error": "Model not loaded"}
            return
        
        try:
            gen_params = {
                "max_tokens": max_tokens,
                "temperature": self.config.get("temperature", 0.7),
                "top_p": self.config.get("top_p", 0.9),
                "top_k": self.config.get("top_k", 40),
                "repeat_penalty": self.config.get("repeat_penalty", 1.1),
                "stop": ["\n\n", "def ", "class ", "import "],
                "stream": True,
                **kwargs
            }
            
            accumulated_text = ""
            start_time = time.time()
            
            for chunk in self.llm(prompt, **gen_params):
                if isinstance(chunk, dict) and "choices" in chunk:
                    text = chunk["choices"][0]["text"]
                    accumulated_text += text
                    
                    yield {
                        "text": text,
                        "accumulated": accumulated_text,
                        "tokens_generated": len(accumulated_text.split()),
                        "inference_time": time.time() - start_time
                    }
                else:
                    # Handle different response format
                    yield {"chunk": chunk, "inference_time": time.time() - start_time}
                    
        except Exception as e:
            self.logger.error(f"Stream generation failed: {e}")
            yield {"error": str(e)}
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        if not self.loaded:
            return {"error": "Model not loaded"}
        
        try:
            return {
                "model_path": self.model_path,
                "file_size": os.path.getsize(self.model_path),
                "file_size_mb": os.path.getsize(self.model_path) / (1024 * 1024),
                "config": self.config,
                "loaded": self.loaded,
                "library": "llama-cpp-python",
                "gpu_layers": self.config["n_gpu_layers"],
                "context_length": self.config["n_ctx"]
            }
        except Exception as e:
            return {"error": str(e)}
    
    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.loaded and self.llm is not None
    
    def unload(self):
        """Unload the model"""
        if self.llm:
            del self.llm
            self.llm = None
        self.loaded = False
        self.logger.info("Model unloaded")

class RealModelLoader:
    """Model loader that uses real GGUF models"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize model loader"""
        self.logger = get_logger("real_model_loader", "inference")
        self.config = config or {}
        self.current_model: Optional[RealGGUFModel] = None
        self.model_path: Optional[str] = None
        
        # Default model path
        self.default_model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
    
    def load_model(self, model_path: Optional[str] = None) -> bool:
        """Load a model"""
        if not model_path:
            model_path = self.default_model_path
        
        if self.current_model and self.model_path == model_path and self.current_model.is_loaded():
            self.logger.info("Model already loaded")
            return True
        
        # Unload existing model
        if self.current_model:
            self.current_model.unload()
        
        # Create and load new model
        self.current_model = RealGGUFModel(model_path, self.config)
        success = self.current_model.load()
        
        if success:
            self.model_path = model_path
            self.logger.info(f"Model loaded: {os.path.basename(model_path)}")
        else:
            self.current_model = None
            self.model_path = None
        
        return success
    
    def get_model(self) -> Optional[RealGGUFModel]:
        """Get current model"""
        return self.current_model
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        if not self.current_model:
            return {"error": "No model loaded"}
        
        info = self.current_model.get_model_info()
        info["current_model_path"] = self.model_path
        return info
    
    def is_model_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.current_model is not None and self.current_model.is_loaded()
    
    def unload_model(self):
        """Unload current model"""
        if self.current_model:
            self.current_model.unload()
            self.current_model = None
            self.model_path = None
            self.logger.info("Model unloaded")