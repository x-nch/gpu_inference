"""
Tests for GGUF tokenizer
"""
import pytest
from src.gguf.tokenizer import GGUFTokenizer

def test_tokenizer_initialization():
    """Test tokenizer initialization"""
    tokenizer = GGUFTokenizer()
    
    assert tokenizer.vocab == {}
    assert tokenizer.token_to_id == {}
    assert tokenizer.special_tokens == {}
    assert tokenizer.vocab_size() == 0

def test_load_empty_metadata():
    """Test loading with empty metadata"""
    tokenizer = GGUFTokenizer()
    tokenizer.load_from_gguf_metadata({})
    
    # Should still have special tokens
    assert tokenizer.unk_token in tokenizer.special_tokens
    assert tokenizer.bos_token in tokenizer.special_tokens
    assert tokenizer.eos_token in tokenizer.special_tokens

def test_load_simple_metadata():
    """Test loading with simple metadata"""
    tokenizer = GGUFTokenizer()
    
    metadata = {
        'tokenizer.ggml.tokens': ['hello', 'world'],
        'tokenizer.ggml.token_type': [1, 1]
    }
    
    tokenizer.load_from_gguf_metadata(metadata)
    
    assert 'hello' in tokenizer.token_to_id
    assert 'world' in tokenizer.token_to_id
    assert tokenizer.vocab_size() >= 2

def test_encode_decode_simple():
    """Test simple encode/decode"""
    tokenizer = GGUFTokenizer()
    
    metadata = {
        'tokenizer.ggml.tokens': ['h', 'e', 'l', 'o'],
        'tokenizer.ggml.token_type': [1, 1, 1, 1]
    }
    
    tokenizer.load_from_gguf_metadata(metadata)
    
    # Test encoding
    text = "hello"
    tokens = tokenizer.encode(text)
    assert isinstance(tokens, list)
    assert len(tokens) > 0  # Should have at least BOS + chars + EOS
    
    # Test decoding (will be basic for now)
    decoded = tokenizer.decode(tokens)
    assert isinstance(decoded, str)

def test_estimate_tokens():
    """Test token estimation"""
    tokenizer = GGUFTokenizer()
    
    # Basic estimation
    assert tokenizer.estimate_tokens("") == 1  # min 1
    assert tokenizer.estimate_tokens("hello") == 1  # 5 chars // 4 = 1
    assert tokenizer.estimate_tokens("hello world") == 2  # 11 chars // 4 = 2

def test_tokenizer_validation():
    """Test tokenizer validation"""
    tokenizer = GGUFTokenizer()
    
    # Empty tokenizer should fail validation
    assert not tokenizer.validate()
    
    # Add some basic tokens
    metadata = {
        'tokenizer.ggml.tokens': ['test'],
        'tokenizer.ggml.token_type': [1]
    }
    
    tokenizer.load_from_gguf_metadata(metadata)
    
    # Should pass validation now
    assert tokenizer.validate()

def test_get_tokenizer_info():
    """Test tokenizer info"""
    tokenizer = GGUFTokenizer()
    
    metadata = {
        'tokenizer.ggml.tokens': ['test'],
        'tokenizer.ggml.token_type': [1]
    }
    
    tokenizer.load_from_gguf_metadata(metadata)
    
    info = tokenizer.get_info()
    assert 'vocab_size' in info
    assert 'special_tokens' in info
    assert 'has_special_tokens' in info
    assert 'valid' in info
    assert info['vocab_size'] >= 1