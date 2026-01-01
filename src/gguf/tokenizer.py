"""
Basic tokenizer for GGUF models

Simple tokenizer implementation for Phase 1.
"""
from typing import List, Dict, Optional, Tuple, Any
import json

class GGUFTokenizer:
    """Simple tokenizer for GGUF models"""
    
    def __init__(self):
        """Initialize tokenizer"""
        self.vocab: Dict[int, str] = {}
        self.token_to_id: Dict[str, int] = {}
        self.special_tokens: Dict[str, int] = {}
        self.unk_token = "<unk>"
        self.bos_token = "<s>"
        self.eos_token = "</s>"
        
    def load_from_gguf_metadata(self, metadata: Dict[str, Any]) -> None:
        """Load tokenizer from GGUF metadata"""
        # Get tokens from metadata
        tokens = metadata.get('tokenizer.ggml.tokens', [])
        token_types = metadata.get('tokenizer.ggml.token_type', [])
        
        # Build vocabulary
        self.vocab = {}
        self.token_to_id = {}
        
        for i, (token_str, token_type) in enumerate(zip(tokens, token_types)):
            if isinstance(token_str, bytes):
                token_str = token_str.decode('utf-8', errors='ignore')
            
            self.vocab[i] = token_str
            self.token_to_id[token_str] = i
            
            # Track special tokens
            if token_type and token_type > 0:  # Special tokens have type > 0
                self.special_tokens[token_str] = i
        
        # Add common special tokens if not present
        self._ensure_special_tokens()
    
    def _ensure_special_tokens(self) -> None:
        """Ensure common special tokens exist"""
        if self.unk_token not in self.special_tokens:
            # Find an unused ID or use a reasonable default
            unk_id = len(self.vocab) if len(self.vocab) > 0 else 0
            self.special_tokens[self.unk_token] = unk_id
            self.vocab[unk_id] = self.unk_token
            self.token_to_id[self.unk_token] = unk_id
        
        if self.bos_token not in self.special_tokens:
            bos_id = len(self.vocab) if len(self.vocab) > 0 else 1
            self.special_tokens[self.bos_token] = bos_id
            self.vocab[bos_id] = self.bos_token
            self.token_to_id[self.bos_token] = bos_id
            
        if self.eos_token not in self.special_tokens:
            eos_id = len(self.vocab) if len(self.vocab) > 0 else 2
            self.special_tokens[self.eos_token] = eos_id
            self.vocab[eos_id] = self.eos_token
            self.token_to_id[self.eos_token] = eos_id
    
    def encode(self, text: str) -> List[int]:
        """Encode text to token IDs (simple implementation)"""
        if not text:
            return []
        
        # Simple character-level tokenization for Phase 1
        # This is very basic - will be improved in later phases
        tokens = []
        
        # Add BOS token
        if self.bos_token in self.special_tokens:
            tokens.append(self.special_tokens[self.bos_token])
        
        # Character-level encoding (temporary)
        for char in text:
            if char in self.token_to_id:
                tokens.append(self.token_to_id[char])
            elif self.unk_token in self.special_tokens:
                tokens.append(self.special_tokens[self.unk_token])
        
        # Add EOS token
        if self.eos_token in self.special_tokens:
            tokens.append(self.special_tokens[self.eos_token])
        
        return tokens
    
    def decode(self, token_ids: List[int]) -> str:
        """Decode token IDs to text"""
        if not token_ids:
            return ""
        
        text_parts = []
        for token_id in token_ids:
            if token_id in self.vocab:
                token_str = self.vocab[token_id]
                # Skip special tokens in output
                if token_str not in [self.bos_token, self.eos_token]:
                    text_parts.append(token_str)
            else:
                # Unknown token
                if self.unk_token in self.special_tokens:
                    text_parts.append(self.unk_token)
        
        return "".join(text_parts)
    
    def vocab_size(self) -> int:
        """Get vocabulary size"""
        return len(self.vocab)
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate number of tokens for text"""
        # Rough estimation: 1 token ≈ 4 characters for most text
        # More accurate would use actual tokenization
        return max(1, len(text) // 4)
    
    def validate(self) -> bool:
        """Validate tokenizer state"""
        if not self.vocab:
            return False
        
        if not self.token_to_id:
            return False
        
        # Check that vocab and token_to_id are consistent
        for token_id, token_str in self.vocab.items():
            if self.token_to_id.get(token_str) != token_id:
                return False
        
        return True
    
    def get_info(self) -> Dict[str, Any]:
        """Get tokenizer information"""
        return {
            'vocab_size': self.vocab_size(),
            'special_tokens': list(self.special_tokens.keys()),
            'has_special_tokens': len(self.special_tokens) > 0,
            'valid': self.validate()
        }