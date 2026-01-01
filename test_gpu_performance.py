#!/usr/bin/env python3
"""
Test llama-cpp-python with GPU acceleration
"""
import os
import time
from llama_cpp import Llama

def test_gpu_acceleration():
    """Test CPU vs GPU performance"""
    print("🚀 Testing llama-cpp-python GPU Acceleration")
    print("=" * 50)
    
    model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
    
    if not os.path.exists(model_path):
        print(f"❌ Model not found: {model_path}")
        return False
    
    # Test configurations
    configs = [
        {"n_gpu_layers": 0, "name": "CPU Only"},
        {"n_gpu_layers": 10, "name": "GPU Layers 10"},
        {"n_gpu_layers": 25, "name": "GPU Layers 25"},
        {"n_gpu_layers": -1, "name": "All GPU Layers"},
    ]
    
    prompt = "def fibonacci(n):"
    print(f"Prompt: {prompt}")
    
    results = []
    
    for config in configs:
        print(f"\n🔧 Testing: {config['name']}")
        
        try:
            start_time = time.time()
            
            llm = Llama(
                model_path=model_path,
                n_ctx=2048,
                n_gpu_layers=config["n_gpu_layers"],
                verbose=False,
                n_threads=4
            )
            
            load_time = time.time() - start_time
            
            # Test inference
            start_time = time.time()
            output = llm(
                prompt,
                max_tokens=50,
                temperature=0.7,
                top_p=0.9,
                stop=["\n\n", "def "]
            )
            inference_time = time.time() - start_time
            
            generated_text = output["choices"][0]["text"]
            tokens_per_sec = len(output["choices"][0]["text"].split()) / inference_time
            
            result = {
                "config": config["name"],
                "n_gpu_layers": config["n_gpu_layers"],
                "load_time": load_time,
                "inference_time": inference_time,
                "tokens_per_sec": tokens_per_sec,
                "generated": generated_text[:100] + "..." if len(generated_text) > 100 else generated_text
            }
            
            results.append(result)
            
            print(f"   ✅ Load time: {load_time:.2f}s")
            print(f"   ✅ Inference time: {inference_time:.2f}s")
            print(f"   ✅ Tokens/sec: {tokens_per_sec:.1f}")
            print(f"   ✅ Generated: {generated_text[:80]}...")
            
        except Exception as e:
            print(f"   ❌ Failed: {e}")
            continue
    
    # Summary
    print(f"\n📊 Performance Summary:")
    print("-" * 40)
    for result in results:
        print(f"{result['config']:<20} | Load: {result['load_time']:5.2f}s | Infer: {result['inference_time']:5.2f}s | {result['tokens_per_sec']:6.1f} tok/s")
    
    # Find best config
    if results:
        best = max(results, key=lambda x: x["tokens_per_sec"])
        print(f"\n🏆 Best configuration: {best['config']} ({best['tokens_per_sec']:.1f} tok/s)")
        return best
    else:
        return None

def test_streaming():
    """Test streaming generation"""
    print(f"\n🌊 Testing Streaming Generation:")
    print("-" * 30)
    
    model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
    
    try:
        llm = Llama(
            model_path=model_path,
            n_ctx=2048,
            n_gpu_layers=25,  # Use a good GPU layer count
            verbose=False
        )
        
        prompt = "# Python class for a calculator"
        print(f"Prompt: {prompt}")
        print("Generated: ", end="", flush=True)
        
        for chunk in llm(prompt, max_tokens=30, stream=True):
            text = chunk["choices"][0]["text"]
            print(text, end="", flush=True)
        
        print("\n✅ Streaming working!")
        return True
        
    except Exception as e:
        print(f"❌ Streaming failed: {e}")
        return False

if __name__ == "__main__":
    best_config = test_gpu_acceleration()
    test_streaming()
    
    if best_config:
        print(f"\n🎯 Recommended settings:")
        print(f"   n_gpu_layers: {best_config['n_gpu_layers']}")
        print(f"   Expected performance: {best_config['tokens_per_sec']:.1f} tok/s")