"""
GGUF Analysis Tool

Utility to analyze GGUF files for Phase 1 validation.
"""
import sys
import os
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.gguf.reader import GGUFReader

def analyze_gguf_file(file_path: str) -> dict:
    """Analyze GGUF file and return information"""
    result = {
        'file_path': file_path,
        'valid': False,
        'model_info': {},
        'error': None
    }
    
    try:
        with GGUFReader(file_path) as reader:
            reader.open()
            
            if not reader.validate():
                result['error'] = "Invalid GGUF format"
                return result
            
            result['valid'] = True
            result['model_info'] = reader.get_model_info()
            
            # Add tensor info
            result['tensors'] = [
                {
                    'name': tensor.name,
                    'shape': tensor.shape,
                    'dtype': tensor.dtype.name if hasattr(tensor.dtype, 'name') else str(tensor.dtype),
                    'elements': tensor.total_elements()
                }
                for tensor in reader.tensors[:5]  # First 5 tensors
            ]
            
    except FileNotFoundError:
        result['error'] = "File not found"
    except Exception as e:
        result['error'] = str(e)
    
    return result

def main():
    """Main analysis function"""
    print("🔍 GGUF File Analyzer")
    print("=" * 40)
    
    # Check common model locations
    model_paths = [
        "models/stable-code-3b.Q4_K_M.gguf",
        "../models/stable-code-3b.Q4_K_M.gguf", 
        "/home/xnch/nexi/inference_for_opecode/runtime/models/deepseek-coder-1.3b/deepseek-coder-1.3b-instruct.Q4_K_M.gguf",
        # Add more paths as needed
    ]
    
    analyzed_files = []
    
    for model_path in model_paths:
        if Path(model_path).exists():
            print(f"\n📁 Analyzing: {model_path}")
            analysis = analyze_gguf_file(model_path)
            analyzed_files.append(analysis)
            
            if analysis['valid']:
                info = analysis['model_info']
                print(f"  ✅ Valid GGUF file")
                print(f"  🏗️  Architecture: {info.get('architecture', 'unknown')}")
                print(f"  📊 File Type: {info.get('file_type', 'unknown')}")
                print(f"  📚 Vocab Size: {info.get('vocab_size', 0):,}")
                print(f"  📝 Context Length: {info.get('context_length', 0):,}")
                print(f"  🔢 Tensor Count: {info.get('tensor_count', 0):,}")
                print(f"  💾 File Size: {info.get('file_size', 0) / (1024**3):.2f} GB")
                
                # Show sample tensors
                if 'tensors' in analysis and analysis['tensors']:
                    print(f"  📋 Sample Tensors:")
                    for tensor in analysis['tensors'][:3]:
                        elements = tensor['elements']
                        shape = 'x'.join(map(str, tensor['shape']))
                        print(f"     {tensor['name']}: {shape} ({elements:,} elements)")
            else:
                print(f"  ❌ Invalid file: {analysis['error']}")
        else:
            print(f"\n📁 Not found: {model_path}")
    
    # Summary
    print(f"\n📋 Summary:")
    valid_files = sum(1 for f in analyzed_files if f['valid'])
    print(f"  Analyzed files: {len(analyzed_files)}")
    print(f"  Valid files: {valid_files}")
    print(f"  Invalid files: {len(analyzed_files) - valid_files}")
    
    if valid_files == 0:
        print(f"\n⚠️  No valid GGUF files found.")
        print(f"   Common locations checked:")
        for path in model_paths:
            print(f"     - {path}")
        print(f"\n   💡 To analyze a specific file:")
        print(f"     python3 scripts/analyze_gguf.py <path_to_file.gguf>")
    
    return valid_files > 0

if __name__ == "__main__":
    # Allow command line argument for specific file
    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        print(f"🔍 Analyzing: {file_path}")
        analysis = analyze_gguf_file(file_path)
        print(json.dumps(analysis, indent=2))
    else:
        main()