"""
Structured logging setup for Phase 0

Provides multi-file logging with rotation and structured output.
"""
import logging
import logging.handlers
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

class StructuredFormatter(logging.Formatter):
    """JSON formatter for structured logging"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_data)

class LoggerManager:
    """Centralized logger management"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self._loggers = {}
        
        # Create log directory structure
        (self.log_dir / "server").mkdir(exist_ok=True)
        (self.log_dir / "inference").mkdir(exist_ok=True)
        (self.log_dir / "errors").mkdir(exist_ok=True)
    
    def get_logger(self, name: str, log_type: str = "server") -> logging.Logger:
        """Get or create a logger with proper configuration"""
        logger_key = f"{name}.{log_type}"
        
        if logger_key in self._loggers:
            return self._loggers[logger_key]
        
        logger = logging.getLogger(logger_key)
        logger.setLevel(logging.INFO)
        
        # Clear any existing handlers
        logger.handlers.clear()
        
        # Console handler (non-JSON for development)
        console_handler = logging.StreamHandler(sys.stdout)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
        # File handler with rotation (JSON structured)
        log_file = self.log_dir / log_type / f"{name}.log"
        file_handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=10*1024*1024, backupCount=5
        )
        file_handler.setFormatter(StructuredFormatter())
        logger.addHandler(file_handler)
        
        # Error-specific handler
        if log_type == "errors":
            error_file = self.log_dir / "errors" / f"{name}_error.log"
            error_handler = logging.handlers.RotatingFileHandler(
                error_file, maxBytes=5*1024*1024, backupCount=3
            )
            error_handler.setFormatter(StructuredFormatter())
            error_handler.setLevel(logging.ERROR)
            logger.addHandler(error_handler)
        
        self._loggers[logger_key] = logger
        return logger

# Global logger manager instance
_logger_manager = LoggerManager()

def get_logger(name: str, log_type: str = "server") -> logging.Logger:
    """Get a logger instance"""
    return _logger_manager.get_logger(name, log_type)