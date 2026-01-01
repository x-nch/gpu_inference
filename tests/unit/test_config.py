"""
Tests for configuration loading functionality
"""
import pytest
import tempfile
import os

from src.config.loader import ConfigLoader, load_config

def test_config_loader_init():
    """Test ConfigLoader initialization"""
    loader = ConfigLoader()
    assert loader.config_dir.name == "config"

def test_load_missing_file():
    """Test loading non-existent config file"""
    loader = ConfigLoader()
    
    with pytest.raises(FileNotFoundError):
        loader.load("nonexistent.json")

def test_load_invalid_json():
    """Test loading invalid JSON file"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        f.write("invalid json content")
        f.flush()
        
        # Temporarily change config directory
        loader = ConfigLoader(os.path.dirname(f.name))
        
        with pytest.raises(ValueError):
            loader.load(os.path.basename(f.name))
        
        os.unlink(f.name)

def test_config_validation():
    """Test configuration validation"""
    loader = ConfigLoader()
    
    # Valid config
    config = {"host": "127.0.0.1", "port": 8080}
    schema = {"host": str, "port": int}
    assert loader.validate(config, schema) == True
    
    # Missing key
    config = {"host": "127.0.0.1"}
    with pytest.raises(ValueError):
        loader.validate(config, schema)
    
    # Wrong type
    config = {"host": "127.0.0.1", "port": "8080"}
    with pytest.raises(ValueError):
        loader.validate(config, schema)