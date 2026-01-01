"""
Configuration loader for Phase 0

Handles JSON configuration loading and validation.
"""
import json
import os
from pathlib import Path
from typing import Dict, Any

class ConfigLoader:
    """Configuration loader with validation"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self._cache = {}
    
    def load(self, config_file: str) -> Dict[str, Any]:
        """Load and cache configuration file"""
        if config_file in self._cache:
            return self._cache[config_file]
        
        config_path = self.config_dir / config_file
        
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            self._cache[config_file] = config
            return config
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in {config_file}: {e}")
        except Exception as e:
            raise RuntimeError(f"Failed to load {config_file}: {e}")
    
    def validate(self, config: Dict[str, Any], schema: Dict[str, Any]) -> bool:
        """Basic configuration validation"""
        # Simple validation for Phase 0
        for key, expected_type in schema.items():
            if key not in config:
                raise ValueError(f"Missing required config key: {key}")
            
            if not isinstance(config[key], expected_type):
                raise ValueError(f"Config key {key} must be {expected_type.__name__}")
        
        return True

def load_config(config_file: str = "server.json") -> Dict[str, Any]:
    """Convenience function to load configuration"""
    loader = ConfigLoader()
    return loader.load(config_file)