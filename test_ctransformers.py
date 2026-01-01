#!/usr/bin/env python3
"""
Test ctransformers library with our Stable Code 3B model
"""
import os
import sys
from ctransformers import AutoModelForCausalLM

def test_ctransformers():
    """Test ctransformers with our model"""
    print("🧪 Testing ctransformers with Stable Code 3B")
    print("=" * 50)
    
    model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
    
    if not os.path.exists(model_path):
        print(f"❌ Model not found: {model_path}")
        return False
    
    try:
        print(f"🔧 Loading model: {os.path.basename(model_path)}")
        
        # Load the model
        llm = AutoModelForCausalLM.from_pretrained(
            model_path,
            model_type="stable-code",  # Try stable-code model type
            gpu_layers=0,  # Start with CPU
            context_length=2048,
            temperature=0.7,
            top_p=0.9,
            top_k=40,
            repetition_penalty=1.1,
            last_n_tokens=64,
            seed=-1,
            reset=True,
            stream=False,
            threads=4
        )
        
        print("✅ Model loaded successfully!")
        
        # Test basic inference
        print("\n🔤 Testing text generation...")
        
        prompt = "def fibonacci(n):"
        print(f"Prompt: {prompt}")
        
        # Generate text
        output = llm(
            prompt,
            max_new_tokens=50,
            stop=["\n\n", "def "],  # Stop at new function definitions
            stream=False
        )
        
        print(f"Generated: {output}")
        print("✅ Text generation working!")
        
        # Test streaming
        print("\n🌊 Testing streaming generation...")
        prompt = "# Python function to calculate factorial"
        print(f"Prompt: {prompt}")
        print("Generated: ", end="", flush=True)
        
        for text in llm(prompt, max_new_tokens=30, stream=True):
            print(text, end="", flush=True)
        print("\n✅ Streaming working!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_ctransformers()