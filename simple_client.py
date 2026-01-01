#!/usr/bin/env python3
"""
Simple client to test Phase 3.1 server with clean output
"""
import requests
import json
import sys

def generate_code(prompt, max_tokens=30, temperature=0.7):
    """Generate code and display results cleanly"""
    base_url = "http://127.0.0.1:8080/v1/completions"
    
    try:
        print(f"🔤 Generating code...")
        print(f"📝 Prompt: {prompt}")
        print(f"⚙️  Settings: max_tokens={max_tokens}, temperature={temperature}")
        print("-" * 50)
        
        # Make request
        response = requests.post(
            base_url,
            json={
                "prompt": prompt,
                "max_tokens": max_tokens,
                "temperature": temperature
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract results
            generated_text = data['choices'][0]['text']
            full_code = prompt + generated_text
            
            # Display cleanly
            print(f"✅ Generated Code:")
            print(full_code)
            print("-" * 50)
            
            # Show performance
            perf = data.get('performance', {})
            usage = data.get('usage', {})
            
            print(f"📊 Performance:")
            print(f"   ⏱️  Time: {perf.get('inference_time', 0):.2f}s")
            print(f"   🚀 Speed: {perf.get('tokens_per_second', 0):.1f} tokens/sec")
            print(f"   📝 Tokens: {usage.get('completion_tokens', 0)} generated")
            print(f"   🤖 Model: {data.get('model', 'stable-code-3b')}")
            
            return True
            
        else:
            print(f"❌ Error: {response.status_code}")
            try:
                error = response.json()
                print(f"   Details: {error.get('error', 'Unknown error')}")
            except:
                print(f"   Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Server not running!")
        print("💡 Start server first: python3 src/api/phase3_server.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def interactive_mode():
    """Interactive mode for testing"""
    print("🎯 Phase 3.1 Interactive Code Generation")
    print("=" * 50)
    print("Type 'quit' to exit, 'help' for commands")
    print()
    
    while True:
        try:
            prompt = input("📝 Enter prompt: ").strip()
            
            if prompt.lower() == 'quit':
                print("👋 Goodbye!")
                break
            elif prompt.lower() == 'help':
                print("Commands:")
                print("  help    - Show this help")
                print("  quit    - Exit the program")
                print("  Any text - Generate code from prompt")
                continue
            elif not prompt:
                continue
            
            # Generate with default settings
            generate_code(prompt)
            print()
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except EOFError:
            print("\n👋 Goodbye!")
            break

def main():
    """Main function"""
    if len(sys.argv) > 1:
        # Command line mode
        prompt = " ".join(sys.argv[1:])
        generate_code(prompt)
    else:
        # Interactive mode
        interactive_mode()

if __name__ == "__main__":
    main()