"""
Flask server for Phase 2

Provides HTTP server with health check, model loading, and basic inference endpoints.
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from pathlib import Path
import time

def create_app():
    """Create Flask application with Phase 1 configuration"""
    app = Flask(__name__)
    CORS(app)
    
    @app.route('/health', methods=['GET'])
    def health():
        """Health check endpoint"""
        return jsonify({
            "status": "healthy",
            "version": "0.1.0",
            "phase": "2",
            "components": {
                "server": "running",
                "config": "loaded", 
                "hardware": "detected",
                "gguf_reader": "implemented",
                "model_loader": "implemented",
                "basic_inference": "implemented"
            }
        })
    
    @app.route('/v1/models', methods=['GET'])
    def list_models():
        """List available models (placeholder for Phase 1)"""
        # Check for common model locations
        model_paths = [
            "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf",
            "models/stable-code-3b.Q4_K_M.gguf",
            "../models/stable-code-3b.Q4_K_M.gguf",
            "/home/xnch/nexi/inference_for_opecode/runtime/models/deepseek-coder-1.3b/deepseek-coder-1.3b-instruct.Q4_K_M.gguf"
        ]
        
        available_models = []
        for model_path in model_paths:
            if Path(model_path).exists():
                model_name = Path(model_path).stem
                available_models.append({
                    "id": model_name,
                    "object": "model",
                    "created": 1234567890,
                    "owned_by": "local",
                    "permission": [],
                    "root": "local",
                    "parent": None
                })
        
        return jsonify({
            "object": "list",
            "data": available_models
        })
    
    @app.route('/v1/models/<model_name>', methods=['GET'])
    def get_model(model_name):
        """Get model information"""
        # Phase 1: Basic model info
        return jsonify({
            "id": model_name,
            "object": "model",
            "created": 1234567890,
            "owned_by": "local",
            "permission": [],
            "root": "local",
            "parent": None,
            "format": "gguf",
            "status": "available"
        })
    
    @app.route('/v1/gguf/info', methods=['POST'])
    def analyze_gguf():
        """Analyze GGUF file (Phase 1 testing)"""
        try:
            data = request.get_json()
            if not data or 'file_path' not in data:
                return jsonify({"error": "file_path required"}), 400
            
            file_path = data['file_path']
            
            # Try to analyze the file
            try:
                from src.gguf.reader import GGUFReader
            except ImportError as e:
                return jsonify({"error": f"GGUF reader not available: {e}"}), 500
            
            try:
                with GGUFReader(file_path) as reader:
                    reader.open()
                    
                    if not reader.validate():
                        return jsonify({"error": "Invalid GGUF file"}), 400
                    
                    info = reader.get_model_info()
                    return jsonify({
                        "valid": True,
                        "model_info": info
                    })
                    
            except Exception as e:
                return jsonify({
                    "valid": False,
                    "error": str(e)
                }), 400
                    
        except ImportError:
            return jsonify({"error": "GGUF reader not available"}), 501
    
    @app.route('/v1/completions', methods=['POST'])
    def text_completions():
        """OpenAI-compatible text completion (Phase 2)"""
        try:
            # Get basic inference
            from ..core.inference import BasicInference
            from ..core.model_loader import ModelLoader
            
            # Initialize components
            try:
                from ..core.inference import BasicInference
                from ..core.model_loader import ModelLoader
                from ..core.real_inference import RealInferenceEngine
                inference = BasicInference()
                model_loader = ModelLoader()
            except ImportError as e:
                return jsonify({"error": f"Inference not available: {e}"}), 500
            
            # Parse request
            data = request.get_json()
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400
            
            prompt = data.get('prompt', '')
            max_tokens = data.get('max_tokens', 100)
            temperature = data.get('temperature', 0.7)
            
            # Load Stable Code 3B model
            model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
            model = model_loader.load_model(model_path, "stable-code-3b")
            
            if not model:
                return jsonify({"error": "Failed to load model"}), 500
            
            # Configure inference
            inference.load_model(model)
            inference.configure_generation(
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Generate text
            result = inference.generate(prompt, max_tokens)
            
            # Format OpenAI response
            return jsonify({
                "id": f"cmpl-{int(time.time())}",
                "object": "text_completion",
                "created": int(time.time()),
                "model": "stable-code-3b",
                "choices": [{
                    "text": result.get('text', ''),
                    "index": 0,
                    "logprobs": None,
                    "finish_reason": result.get('finish_reason', 'stop')
                }],
                "usage": {
                    "prompt_tokens": result.get('prompt_tokens', 0),
                    "completion_tokens": result.get('generated_tokens', 0),
                    "total_tokens": result.get('total_tokens', 0)
                }
            })
            
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        
        # Phase 3.1: Real Model Endpoints
        @app.route('/v3/completions', methods=['POST'])
        def real_completions():
            """Real model completions endpoint using llama-cpp-python"""
            try:
                from ..core.real_inference import RealInferenceEngine
                
                # Initialize real inference engine
                engine = RealInferenceEngine()
                
                # Load model
                if not engine.load_model():
                    return jsonify({"error": "Failed to load real model"}), 500
                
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
                
                # Generate using real model
                if stream:
                    def generate():
                        for chunk in engine.generate_stream(
                            prompt,
                            max_tokens=max_tokens,
                            temperature=temperature,
                            top_p=top_p,
                            top_k=top_k
                        ):
                            yield f"data: {chunk}\n\n"
                        yield "data: [DONE]\n\n"
                    
                    from flask import Response
                    return Response(generate(), mimetype='text/plain')
                else:
                    result = engine.generate(
                        prompt,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        top_p=top_p,
                        top_k=top_k
                    )
                    
                    return jsonify({
                        "text": result["text"],
                        "prompt": prompt,
                        "tokens_generated": result["tokens_generated"],
                        "inference_time": result["inference_time"],
                        "tokens_per_second": result["tokens_per_second"],
                        "model_info": result["model_info"],
                        "usage": {
                            "prompt_tokens": 0,  # Would need tokenizer
                            "completion_tokens": result["tokens_generated"],
                            "total_tokens": result["tokens_generated"]
                        }
                    })
                    
            except ImportError:
                return jsonify({"error": "Real inference not available - install llama-cpp-python"}), 501
            except Exception as e:
                return jsonify({"error": f"Real inference failed: {str(e)}"}), 500
        
        @app.route('/v3/model', methods=['GET'])
        def get_real_model_info():
            """Get real model information"""
            try:
                from ..core.real_inference import RealInferenceEngine
                
                engine = RealInferenceEngine()
                
                # Try to load model
                engine.load_model()
                
                return jsonify(engine.get_model_info())
                
            except ImportError:
                return jsonify({"error": "Real inference not available - install llama-cpp-python"}), 501
            except Exception as e:
                return jsonify({"error": f"Failed to get model info: {str(e)}"}), 500
        
        @app.route('/v3/engine', methods=['GET'])
        def get_real_engine_info():
            """Get real inference engine information"""
            try:
                from ..core.real_inference import RealInferenceEngine
                
                engine = RealInferenceEngine()
                return jsonify(engine.get_engine_info())
                
            except ImportError:
                return jsonify({"error": "Real inference not available - install llama-cpp-python"}), 501
            except Exception as e:
                return jsonify({"error": f"Failed to get engine info: {str(e)}"}), 500
        
        # Update health endpoint to include Phase 3.1
        @app.route('/v3/health', methods=['GET'])
        def health_v3():
            """Health check with Phase 3.1 status"""
            try:
                from ..core.real_inference import RealInferenceEngine
                real_engine_available = True
                real_engine = RealInferenceEngine()
                real_engine_info = real_engine.get_engine_info()
            except ImportError:
                real_engine_available = False
                real_engine_info = {"error": "llama-cpp-python not installed"}
            except Exception as e:
                real_engine_available = False
                real_engine_info = {"error": str(e)}
            
            return jsonify({
                "status": "healthy",
                "version": "0.3.1",
                "phase": "3.1",
                "components": {
                    "server": "running",
                    "config": "loaded", 
                    "hardware": "detected",
                    "gguf_reader": "implemented",
                    "model_loader": "implemented",
                    "basic_inference": "implemented",
                    "real_inference": "implemented" if real_engine_available else "unavailable"
                },
                "real_inference": real_engine_info,
                "model_loaded": real_engine_info.get("model_loaded", False) if real_engine_available else False
            })
    
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=8080, debug=False)