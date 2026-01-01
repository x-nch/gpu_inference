#!/usr/bin/env python3
"""
Quick test to verify Phase 3.1 server is working
"""
import requests
import json
import time

def test_server():
    base_url = "http://127.0.0.1:8080"
    
    print("🧪 Testing Phase 3.1 Server")
    print("=" * 40)
    
    try:
        # Test 1: Health
        print("1. Health check...")
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {data['status']}")
            print(f"   ✅ Phase: {data['phase']}")
        else:
            print(f"   ❌ Health failed: {response.status_code}")
            return False
        
        # Test 2: Completions
        print("\n2. Code generation...")
        test_data = {
            "prompt": "def fibonacci(n):",
            "max_tokens": 20,
            "temperature": 0.7
        }
        
        start_time = time.time()
        response = requests.post(
            f"{base_url}/v1/completions",
            json=test_data,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            generated = data['choices'][0]['text']
            perf = data.get('performance', {})
            
            print(f"   ✅ Generated: {test_data['prompt']}{generated}")
            print(f"   ✅ Time: {perf.get('inference_time', 0):.2f}s")
            print(f"   ✅ Speed: {perf.get('tokens_per_second', 0):.1f} tok/s")
            print(f"   ✅ Tokens: {data.get('usage', {}).get('completion_tokens', 0)}")
        else:
            print(f"   ❌ Completions failed: {response.status_code}")
            try:
                error = response.json()
                print(f"   ❌ Error: {error.get('error', 'Unknown')}")
            except:
                print(f"   ❌ Response: {response.text}")
            return False
        
        print(f"\n🎉 Phase 3.1 Server is WORKING!")
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Server not running")
        print("💡 Start server first: python3 src/api/phase3_server.py")
        return False
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_server()
    
    if success:
        print(f"\n🚀 Server Ready!")
        print(f"   API: {base_url}/v1/completions")
        print(f"   Health: {base_url}/health")
    else:
        print(f"\n🔧 Check server logs for issues")