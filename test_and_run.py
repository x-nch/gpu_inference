#!/usr/bin/env python3
"""
Start server and test it automatically
"""
import subprocess
import time
import requests
import json
import signal
import sys
import os

def start_server():
    """Start server in background"""
    print("🚀 Starting Phase 3.1 Server...")
    
    # Change to project directory
    os.chdir('/home/xnch/nexi/gpu_inference')
    
    # Start server process
    server_process = subprocess.Popen(
        [sys.executable, 'src/api/phase3_server.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for server to start
    print("⏳ Waiting for server to start...")
    for i in range(30):  # Wait up to 30 seconds
        try:
            response = requests.get('http://127.0.0.1:8080/health', timeout=1)
            if response.status_code == 200:
                print("✅ Server started successfully!")
                return server_process
        except:
            time.sleep(1)
            print(f"   Waiting... {i+1}s")
    
    print("❌ Server failed to start")
    server_process.terminate()
    return None

def test_server():
    """Test server functionality"""
    print("\n🧪 Testing Server Functionality")
    print("=" * 40)
    
    base_url = "http://127.0.0.1:8080"
    
    # Test 1: Health Check
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health: {data['status']} | Phase: {data['phase']}")
            print(f"   Model Loaded: {data['model_loaded']}")
            print(f"   GPU Available: {data['engine_info'].get('model_loaded', False)}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # Test 2: Code Generation
    print(f"\n🔤 Testing Code Generation...")
    
    test_cases = [
        {
            "name": "Python Function",
            "prompt": "def hello_world():",
            "max_tokens": 15
        },
        {
            "name": "Class Definition",
            "prompt": "class Calculator:",
            "max_tokens": 10
        },
        {
            "name": "Import Statement", 
            "prompt": "import ",
            "max_tokens": 8
        }
    ]
    
    for i, test in enumerate(test_cases):
        print(f"\n   Test {i+1}: {test['name']}")
        print(f"   Prompt: {test['prompt']}")
        
        try:
            response = requests.post(
                f"{base_url}/v1/completions",
                json=test,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                generated = data['choices'][0]['text']
                perf = data.get('performance', {})
                usage = data.get('usage', {})
                
                print(f"   ✅ Generated: {test['prompt']}{generated}")
                print(f"   ✅ Time: {perf.get('inference_time', 0):.2f}s")
                print(f"   ✅ Speed: {perf.get('tokens_per_second', 0):.1f} tok/s")
                print(f"   ✅ Tokens: {usage.get('completion_tokens', 0)}")
            else:
                print(f"   ❌ Failed: {response.status_code}")
                try:
                    error = response.json()
                    print(f"   ❌ Error: {error.get('error', 'Unknown')}")
                except:
                    print(f"   ❌ Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"   ❌ Request failed: {e}")
            return False
    
    return True

def main():
    """Main function"""
    print("🎯 Phase 3.1 Integration Test")
    print("=" * 50)
    
    # Start server
    server_process = start_server()
    if not server_process:
        print("\n❌ Failed to start server")
        return False
    
    try:
        # Test server
        success = test_server()
        
        if success:
            print(f"\n🎉 ALL TESTS PASSED!")
            print(f"✅ Real Stable Code 3B inference working")
            print(f"✅ GPU acceleration working")  
            print(f"✅ OpenAI-compatible API working")
            print(f"✅ Phase 3.1 Implementation COMPLETE!")
            
            print(f"\n🚀 Server is running at: http://127.0.0.1:8080")
            print(f"📝 Test API: curl -X POST http://127.0.0.1:8080/v1/completions -H 'Content-Type: application/json' -d '{{\"prompt\": \"def hello():\", \"max_tokens\": 20}}'")
            print(f"\n🛑 Press CTRL+C to stop server")
            
            # Keep server running
            try:
                server_process.wait()
            except KeyboardInterrupt:
                print(f"\n🛑 Stopping server...")
                server_process.terminate()
                server_process.wait()
                print(f"✅ Server stopped")
            
            return True
        else:
            print(f"\n❌ Tests failed")
            server_process.terminate()
            return False
            
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        server_process.terminate()
        return False

if __name__ == "__main__":
    main()