"""
Main application entry point for Phase 0

Initializes and starts the inference server.
"""
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.api.server import create_app
from src.config.loader import load_config
from src.utils.hardware import detect_hardware
from src.monitoring.logger import get_logger

def main():
    """Main application entry point"""
    
    # Initialize logging
    logger = get_logger("nexi_inference", "server")
    logger.info("Starting Nexi Inference Engine - Phase 1")
    
    try:
        # Load configuration
        logger.info("Loading configuration...")
        try:
            config = load_config("server.json")
            logger.info(f"Configuration loaded successfully: {config}")
        except FileNotFoundError:
            logger.warning("server.json not found, using defaults")
            config = {
                "host": "127.0.0.1",
                "port": 8080,
                "debug": False
            }
        
        # Detect hardware
        logger.info("Detecting hardware...")
        hardware = detect_hardware()
        logger.info(f"Hardware detected: {hardware}")
        
        # Validate hardware requirements
        if not hardware["gpu"]["cuda_available"]:
            logger.warning("CUDA not available - will use CPU only")
        
        if hardware["gpu"]["vram_total"] < 4000:  # 4GB
            logger.warning(f"Low VRAM detected: {hardware['gpu']['vram_total']}MB")
        
        # Create and configure Flask app
        logger.info("Creating Flask application...")
        app = create_app()
        
        # Start server
        host = config.get("host", "127.0.0.1")
        port = config.get("port", 8080)
        debug = config.get("debug", False)
        
        logger.info(f"Starting server on http://{host}:{port}")
        app.run(host=host, port=port, debug=debug)
        
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()