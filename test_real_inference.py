#!/usr/bin/env python3
"""
Test the new RealInferenceEngine
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_real_inference():
    """Test the real inference engine"""
    print("🧪 Testing RealInferenceEngine")
    print("=" * 40)
    
    try:
        from core.real_inference import RealInferenceEngine
        
        # Create engine
        engine = RealInferenceEngine()
        print("✅ RealInferenceEngine created")
        
        # Check engine info
        info = engine.get_engine_info()
        print(f"🔧 Engine: {info['engine_type']}")
        print(f"📚 Library: {info['library']}")
        print(f"⚡ Capabilities: {', '.join(info['capabilities'])}")
        
        # Load model
        print(f"\n🔧 Loading model...")
        success = engine.load_model()
        
        if not success:
            print("❌ Failed to load model")
            return False
        
        print("✅ Model loaded successfully!")
        
        # Get model info
        model_info = engine.get_model_info()
        print(f"📊 Model: {os.path.basename(model_info.get('model_path', 'unknown'))}")
        print(f"💾 Size: {model_info.get('file_size_mb', 0):.1f}MB")
        print(f"🎮 GPU Layers: {model_info.get('gpu_layers', 'unknown')}")
        
        # Test generation
        print(f"\n🔤 Testing text generation...")
        
        prompts = [
            "def fibonacci(n):",
            "# Python function to sort a list",
            "class Calculator:",
        ]
        
        for i, prompt in enumerate(prompts):
            print(f"\nPrompt {i+1}: {prompt}")
            
            result = engine.generate(
                prompt,
                max_tokens=30,
                temperature=0.7,
                stop=["\n\n", "def ", "class ", "import "]
            )
            
            if "error" in result:
                print(f"❌ Error: {result['error']}")
                continue
            
            generated = result["text"]
            time_taken = result["inference_time"]
            tokens_per_sec = result["tokens_per_second"]
            
            print(f"Generated: {prompt}{generated}")
            print(f"Time: {time_taken:.2f}s | Speed: {tokens_per_sec:.1f} tok/s")
        
        # Test streaming
        print(f"\n🌊 Testing streaming generation...")
        prompt = "# Write a simple function"
        print(f"Prompt: {prompt}")
        print("Generated: ", end="", flush=True)
        
        accumulated = ""
        for chunk in engine.generate_stream(prompt, max_tokens=25):
            if "error" in chunk:
                print(f"\n❌ Stream error: {chunk['error']}")
                break
            
            text = chunk.get("text", "")
            accumulated += text
            print(text, end="", flush=True)
        
        print(f"\n✅ Streaming complete!")
        print(f"Full text: {prompt}{accumulated}")
        
        # Model info summary
        final_info = engine.get_model_info()
        print(f"\n📋 Final Model Status:")
        print(f"   Loaded: {final_info.get('is_loaded', False)}")
        print(f"   Type: {final_info.get('library', 'unknown')}")
        print(f"   GPU Layers: {final_info.get('gpu_layers', 'unknown')}")
        print(f"   Context: {final_info.get('context_length', 'unknown')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_real_inference()
    
    if success:
        print(f"\n🎉 RealInferenceEngine test PASSED!")
        print(f"✅ Ready to integrate with API server")
    else:
        print(f"\n❌ RealInferenceEngine test FAILED")
        print(f"🔧 Need to debug before integration")