"""
Phase 3.1 Flask Server with Real GGUF Model Integration

This server provides real inference capabilities using llama-cpp-python
integrated with our existing architecture.
"""
from flask import Flask, jsonify, request, Response
from flask_cors import CORS
import sys
import os
import json
import time

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from config.loader import ConfigLoader
from utils.hardware import detect_gpu_info, detect_system_info
from monitoring.logger import get_logger
from core.real_inference import RealInferenceEngine

def create_app():
    """Create Flask application for Phase 3.1"""
    app = Flask(__name__)
    CORS(app)
    
    # Initialize components
    logger = get_logger("phase3_server", "server")
    config_loader = ConfigLoader()
    
    # Detect hardware
    gpu_info = detect_gpu_info()
    system_info = detect_system_info()
    hardware_info = {**gpu_info, **system_info}
    
    # Load configuration
    server_config = config_loader.load("server.json")
    logger.info(f"Phase 3.1 Server loaded with config: {server_config}")
    
    # Hardware info already detected above
    logger.info(f"Hardware detected: {hardware_info}")
    
    # Initialize real inference engine
    inference_engine = RealInferenceEngine()
    
    # Global variables
    model_loaded = False
    
    # Make model_loaded accessible in routes
    @app.before_request
    def before_request():
        """Update model_loaded status before each request"""
        global model_loaded
        model_loaded = inference_engine.is_model_loaded()
    
    @app.route('/health', methods=['GET'])
    def health():
        """Health check endpoint"""
        try:
            # Check if real inference is available
            engine_info = inference_engine.get_engine_info()
            model_loaded = inference_engine.is_model_loaded()
        except Exception as e:
            engine_info = {"error": str(e)}
            model_loaded = False
        
        return jsonify({
            "status": "healthy",
            "version": "0.3.1",
            "phase": "3.1",
            "components": {
                "server": "running",
                "config": "loaded", 
                "hardware": "detected",
                "real_inference": "implemented",
                "llama_cpp_python": "available"
            },
            "model_loaded": model_loaded,
            "engine_info": engine_info,
            "hardware": hardware_info
        })
    
    @app.route('/v1/models', methods=['GET'])
    def models():
        """List available models endpoint"""
        global model_loaded
        
        try:
            model_info = None
            if model_loaded:
                model_info = inference_engine.get_model_info()
            
            return jsonify({
                "object": "list",
                "data": [
                    {
                        "id": "stable-code-3b",
                        "object": "model",
                        "created": 1640000000,
                        "owned_by": "local",
                        "permission": [],
                        "root": "stable-code-3b",
                        "parent": None
                    }
                ],
                "model_info": model_info
            })
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/v1/completions', methods=['POST'])
    def completions():
        """OpenAI-compatible completions endpoint"""
        try:
            # Parse request
            data = request.get_json()
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            prompt = data.get('prompt', '')
            max_tokens = data.get('max_tokens', 100)
            temperature = data.get('temperature', 0.7)
            top_p = data.get('top_p', 0.9)
            top_k = data.get('top_k', 40)
            stream = data.get('stream', False)
            
            # Ensure model is loaded
            global model_loaded
            if not model_loaded:
                if not inference_engine.load_model():
                    return jsonify({"error": "Failed to load model"}), 500
                model_loaded = True
            
            # Generate using real model
            if stream:
                def generate():
                    for chunk in inference_engine.generate_stream(
                        prompt,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        top_p=top_p,
                        top_k=top_k
                    ):
                        if "error" in chunk:
                            yield f"data: {json.dumps({'error': chunk['error']})}\n\n"
                            break
                        
                        # Format as OpenAI-compatible streaming
                        stream_chunk = {
                            "id": f"cmpl-{hash(prompt) % 10000}",
                            "object": "text_completion",
                            "created": int(time.time()),
                            "model": "stable-code-3b",
                            "choices": [
                                {
                                    "text": chunk.get("text", ""),
                                    "index": 0,
                                    "logprobs": None,
                                    "finish_reason": None
                                }
                            ]
                        }
                        yield f"data: {json.dumps(stream_chunk)}\n\n"
                    
                    yield "data: [DONE]\n\n"
                
                return Response(generate(), mimetype='text/event-stream')
            
            else:
                result = inference_engine.generate(
                    prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    top_k=top_k
                )
                
                if "error" in result:
                    return jsonify({"error": result["error"]}), 500
                
                # Format as OpenAI-compatible response
                return jsonify({
                    "id": f"cmpl-{hash(prompt) % 10000}",
                    "object": "text_completion",
                    "created": int(time.time()),
                    "model": "stable-code-3b",
                    "choices": [
                        {
                            "text": result["text"],
                            "index": 0,
                            "logprobs": None,
                            "finish_reason": "stop"
                        }
                    ],
                    "usage": {
                        "prompt_tokens": 0,  # Would need tokenizer
                        "completion_tokens": result["tokens_generated"],
                        "total_tokens": result["tokens_generated"]
                    },
                    "performance": {
                        "inference_time": result["inference_time"],
                        "tokens_per_second": result["tokens_per_second"]
                    }
                })
                
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/v1/model', methods=['GET'])
    def model_info():
        """Get model information"""
        try:
            # Ensure model is loaded
            global model_loaded
            if not model_loaded:
                if not inference_engine.load_model():
                    return jsonify({"error": "Failed to load model"}), 500
                model_loaded = True
            
            info = inference_engine.get_model_info()
            
            return jsonify({
                "model_id": "stable-code-3b",
                "model_info": info,
                "engine_info": inference_engine.get_engine_info(),
                "performance": {
                    "library": "llama-cpp-python",
                    "gpu_acceleration": True,
                    "quantization": "Q4_K_M"
                }
            })
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/v1/engine', methods=['GET'])
    def engine_info():
        """Get inference engine information"""
        try:
            return jsonify(inference_engine.get_engine_info())
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    @app.route('/v1/load', methods=['POST'])
    def load_model():
        """Load model endpoint"""
        try:
            data = request.get_json() or {}
            model_path = data.get('model_path', 'models/stable-code-3b/stable-code-3b.Q4_K_M.gguf')
            
            if inference_engine.load_model(model_path):
                global model_loaded
                model_loaded = True
                
                return jsonify({
                    "status": "success",
                    "message": "Model loaded successfully",
                    "model_info": inference_engine.get_model_info()
                })
            else:
                return jsonify({"error": "Failed to load model"}), 500
                
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
    logger.info("Phase 3.1 Flask application created")
    return app

if __name__ == "__main__":
    app = create_app()
    
    # Load configuration
    config_loader = ConfigLoader()
    server_config = config_loader.load("server.json")
    
    host = server_config.get('host', '127.0.0.1')
    port = server_config.get('port', 8080)
    debug = server_config.get('debug', False)
    
    print(f"🚀 Starting Phase 3.1 Inference Server")
    print(f"📍 Server: http://{host}:{port}")
    print(f"🏥 Health: http://{host}:{port}/health")
    print(f"🤖 Model: http://{host}:{port}/v1/model")
    print(f"📝 Completions: http://{host}:{port}/v1/completions")
    
    app.run(host=host, port=port, debug=debug)