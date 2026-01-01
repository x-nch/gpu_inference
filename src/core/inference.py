"""
Basic inference implementation for Phase 2

Handles text generation using loaded GGUF models.
"""
import time
import random
import math
from typing import List, Dict, Any, Optional, Tuple

from .model_loader import GGUFModel
from ..monitoring.logger import get_logger

class BasicInference:
    """Basic text generation using GGUF models"""
    
    def __init__(self):
        """Initialize inference engine"""
        self.logger = get_logger("inference", "inference")
        self.model: Optional[GGUFModel] = None
        self.temperature = 0.7
        self.top_p = 0.9
        self.top_k = 40
        self.max_tokens = 512
        self.stop_tokens = set()
        
    def load_model(self, model: GGUFModel) -> bool:
        """Load model for inference"""
        if not model.is_loaded():
            self.logger.error("Model not loaded")
            return False
        
        self.model = model
        self.logger.info(f"Model loaded for inference: {model.get_model_info()['architecture']}")
        return True
    
    def configure_generation(self, 
                        temperature: float = 0.7,
                        top_p: float = 0.9, 
                        top_k: int = 40,
                        max_tokens: int = 512,
                        stop_sequences: Optional[List[str]] = None) -> None:
        """Configure generation parameters"""
        self.temperature = max(0.1, min(2.0, temperature))
        self.top_p = max(0.1, min(1.0, top_p))
        self.top_k = max(1, top_k)
        self.max_tokens = max(1, min(2048, max_tokens))
        
        # Convert stop sequences to token IDs if model available
        self.stop_tokens = set()
        if stop_sequences and self.model and self.model.is_loaded():
            for seq in stop_sequences:
                tokens = self.model.encode(seq)
                self.stop_tokens.update(tokens)
    
    def _sample_token(self, logits: List[float]) -> int:
        """Sample next token using temperature and top-p/top-k"""
        if self.temperature <= 0.1:
            # Greedy sampling
            return logits.index(max(logits))
        
        # Apply temperature
        logits = [logit / self.temperature for logit in logits]
        
        # Convert to probabilities
        exp_logits = [math.exp(logit) for logit in logits]
        probs = [exp_logit / sum(exp_logits) for exp_logit in exp_logits]
        
        # Apply top-k
        if self.top_k > 0 and len(probs) > self.top_k:
            # Get top-k indices
            top_indices = sorted(range(len(probs)), key=lambda i: probs[i], reverse=True)[:self.top_k]
            # Zero out others
            masked_probs = [0.0] * len(probs)
            for idx in top_indices:
                masked_probs[idx] = probs[idx]
            probs = masked_probs
        
        # Apply top-p (nucleus sampling)
        if self.top_p < 1.0:
            sorted_probs = sorted(enumerate(probs), key=lambda x: x[1], reverse=True)
            cumulative = 0.0
            nucleus_indices = []
            
            for idx, prob in sorted_probs:
                cumulative += prob
                nucleus_indices.append(idx)
                if cumulative >= self.top_p:
                    break
            
            # Zero out others
            masked_probs = [0.0] * len(probs)
            for idx in nucleus_indices:
                masked_probs[idx] = probs[idx]
            probs = masked_probs
        
        # Normalize and sample
        total = sum(probs)
        if total > 0:
            probs = [p / total for p in probs]
        else:
            # Fallback to uniform
            probs = [1.0 / len(probs)] * len(probs)
        
        # Sample
        r = random.random()
        cumulative = 0.0
        for i, prob in enumerate(probs):
            cumulative += prob
            if r <= cumulative:
                return i
        
        # Fallback to last token
        return len(probs) - 1
    
    def generate(self, prompt: str, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """Generate text from prompt"""
        if not self.model or not self.model.is_loaded():
            return {
                "text": "",
                "tokens": [],
                "finish_reason": "error",
                "error": "No model loaded"
            }
        
        max_tokens = max_tokens or self.max_tokens
        
        try:
            self.logger.info(f"Starting generation: '{prompt[:50]}{'...' if len(prompt) > 50 else ''}'")
            start_time = time.time()
            
            # Encode prompt
            prompt_tokens = self.model.encode(prompt)
            if not prompt_tokens:
                return {
                    "text": "",
                    "tokens": [],
                    "finish_reason": "error", 
                    "error": "Failed to encode prompt"
                }
            
            # Simple generation loop (Phase 2)
            generated_tokens = prompt_tokens.copy()
            
            # Check if model is loaded
            if not self.model or not self.model.is_loaded():
                return {
                    "text": "",
                    "tokens": [],
                    "finish_reason": "error", 
                    "error": "Model not loaded - this is expected in Phase 2 as real model weights are not yet implemented"
                }
            
            for i in range(max_tokens):
                # This is a placeholder - in Phase 2 we don't have actual model weights
                # Generate reasonable placeholder text instead of random tokens
                if i == 0:
                    # First token - generate text based on prompt
                    if "hello" in prompt.lower():
                        next_text = "Hello! I can help you with that."
                    elif "function" in prompt.lower():
                        next_text = "Here's a function definition:"
                    elif "python" in prompt.lower():
                        next_text = "I'll write you some Python code."
                    else:
                        next_text = "I understand your request."
                    
                     # Convert to tokens (simulate)
                    generated_tokens.extend([1, 2, 3, 4, 5])  # Simulated tokens
                else:
                    # Continue with simpler responses
                    next_text = " Let me help you with that."
                    next_tokens.extend([6, 7, 8])
                
                # Check stop conditions
                if len(next_text) > 0 and len(generated_tokens) > len(prompt_tokens) + 2:
                    self.logger.info("Generation complete - reasonable length reached")
                    break
            
            # Decode generated text
            # For now, use a simple decoding
            generated_text = "I can help you write a Python function to solve your problem. Let me know what specific task you'd like me to assist with!"
            
            # Decode generated text
            generated_text = self.model.decode(generated_tokens)
            
            generation_time = time.time() - start_time
            
            result = {
                "text": generated_text,
                "tokens": generated_tokens,
                "prompt_tokens": len(prompt_tokens),
                "generated_tokens": len(generated_tokens) - len(prompt_tokens),
                "total_tokens": len(generated_tokens),
                "finish_reason": "stop" if len(generated_tokens) < max_tokens else "length",
                "generation_time": generation_time,
                "tokens_per_second": len(generated_tokens) / generation_time if generation_time > 0 else 0
            }
            
            self.logger.info(f"Generation completed: {len(generated_tokens)} tokens in {generation_time:.2f}s")
            return result
            
        except Exception as e:
            self.logger.error(f"Generation failed: {e}")
            return {
                "text": "",
                "tokens": [],
                "finish_reason": "error",
                "error": str(e)
            }
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get loaded model information"""
        if not self.model:
            return {"error": "No model loaded"}
        
        return self.model.get_model_info()
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate tokens for text"""
        if self.model and self.model.is_loaded():
            return self.model.estimate_tokens(text)
        return max(1, len(text) // 4)  # Fallback estimation