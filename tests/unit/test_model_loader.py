"""
Tests for model loader
"""
import pytest
import tempfile
import os
from pathlib import Path

from src.core.model_loader import GGUFModel, ModelLoader

def test_gguf_model_initialization():
    """Test GGUF model initialization"""
    model = GGUFModel("dummy.gguf")
    
    assert not model.loaded
    assert model.file_path.name == "dummy.gguf"
    assert model.reader is None
    assert model.tokenizer is None
    assert model.load_time == 0

def test_model_loader_initialization():
    """Test model loader initialization"""
    loader = ModelLoader()
    
    assert loader.loaded_models == {}
    assert len(loader.list_loaded_models()) == 0

def test_model_loader_nonexistent_file():
    """Test loading non-existent model"""
    loader = ModelLoader()
    
    model = loader.load_model("nonexistent.gguf")
    assert model is None
    assert len(loader.list_loaded_models()) == 0

def test_model_loader_duplicate_load():
    """Test loading same model twice"""
    # Create a dummy file for testing
    with tempfile.NamedTemporaryFile(suffix='.gguf', delete=False) as f:
        f.write(b'dummy content')
        f.flush()
        
        try:
            loader = ModelLoader()
            
            # First load (will fail due to invalid GGUF)
            model1 = loader.load_model(f.name)
            assert model1 is None  # Expected to fail
            
            # Second load of same file
            model2 = loader.load_model(f.name)
            assert model2 is None  # Should still fail
            
        finally:
            os.unlink(f.name)

def test_model_unload():
    """Test unloading model"""
    loader = ModelLoader()
    
    # Try to unload non-existent model
    result = loader.unload_model("nonexistent")
    assert not result
    
    # Should still be empty
    assert len(loader.list_loaded_models()) == 0

def test_model_cleanup():
    """Test cleanup"""
    loader = ModelLoader()
    
    # Load some dummy models (will fail but test cleanup)
    loader.load_model("dummy1.gguf")
    loader.load_model("dummy2.gguf")
    
    # Cleanup
    loader.cleanup()
    
    # Should be empty
    assert len(loader.list_loaded_models()) == 0

def test_model_file_validation():
    """Test model file validation"""
    loader = ModelLoader()
    
    # Non-existent file
    assert not loader.validate_model_file("nonexistent.gguf")
    
    # Invalid file
    with tempfile.NamedTemporaryFile(suffix='.gguf', delete=False) as f:
        f.write(b'invalid content')
        f.flush()
        
        try:
            assert not loader.validate_model_file(f.name)
        finally:
            os.unlink(f.name)

def test_model_methods_without_load():
    """Test model methods without loaded model"""
    model = GGUFModel("dummy.gguf")
    
    # All should return safe defaults
    assert model.encode("test") == []
    assert model.decode([1, 2, 3]) == ""
    assert model.estimate_tokens("test") == 1  # len("test") // 4
    
    # Info should indicate not loaded
    info = model.get_model_info()
    assert "error" in info