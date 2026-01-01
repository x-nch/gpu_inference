#!/usr/bin/env python3
"""
Test ctransformers with different model types to find the right one
"""
import os
from ctransformers import AutoModelForCausalLM

def test_model_types():
    """Test different model types for Stable Code 3B"""
    print("🧪 Testing different model types for Stable Code 3B")
    print("=" * 55)
    
    model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
    
    if not os.path.exists(model_path):
        print(f"❌ Model not found: {model_path}")
        return False
    
    # Common model types to try
    model_types = [
        "llama",           # Most common
        "mistral",         # Modern models
        "gpt2",            # Base transformer
        "gpt-neox",        # Code models sometimes use this
        "starcoder",       # Code model
        None,              # Let it auto-detect
    ]
    
    for model_type in model_types:
        print(f"\n🔧 Testing model_type: {model_type or 'auto-detect'}")
        
        try:
            kwargs = {
                "model_type": model_type,
                "gpu_layers": 0,
                "context_length": 512,  # Short for testing
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 40,
                "threads": 2,
            }
            
            # Remove None values
            if model_type is None:
                kwargs.pop("model_type")
            
            llm = AutoModelForCausalLM.from_pretrained(
                model_path,
                **kwargs
            )
            
            print(f"✅ SUCCESS with model_type: {model_type or 'auto-detect'}")
            
            # Test quick generation
            prompt = "def hello():"
            output = llm(prompt, max_new_tokens=10)
            print(f"🔤 Test output: {output[:50]}...")
            
            return True, model_type
            
        except Exception as e:
            print(f"❌ Failed: {str(e)[:100]}...")
            continue
    
    print(f"\n❌ All model types failed")
    return False, None

def test_llama_cpp_alternative():
    """Try llama-cpp-python as alternative"""
    print("\n🔄 Testing llama-cpp-python alternative...")
    
    try:
        from llama_cpp import Llama
    except ImportError:
        print("❌ llama-cpp-python not installed")
        print("Installing llama-cpp-python...")
        os.system("pip3 install llama-cpp-python")
        return test_llama_cpp_alternative()
    
    model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
    
    try:
        print(f"🔧 Loading with llama-cpp...")
        llm = Llama(
            model_path=model_path,
            n_ctx=512,
            n_gpu_layers=0,  # Start with CPU
            verbose=False
        )
        
        print("✅ SUCCESS with llama-cpp-python!")
        
        # Test generation
        prompt = "def hello():"
        output = llm(prompt, max_tokens=10)
        print(f"🔤 Test output: {output['choices'][0]['text']}")
        
        return True
        
    except Exception as e:
        print(f"❌ llama-cpp-python failed: {e}")
        return False

if __name__ == "__main__":
    # Try ctransformers first
    success, model_type = test_model_types()
    
    if not success:
        # Try alternative
        alt_success = test_llama_cpp_alternative()
        
        if alt_success:
            print("\n🎯 Recommendation: Use llama-cpp-python")
        else:
            print("\n❌ Both libraries failed - need to investigate further")