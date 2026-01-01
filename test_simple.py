#!/usr/bin/env python3
"""
Simple test for GGUF reading - Phase 2 verification
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_gguf_only():
    """Test just the GGUF reader which should work"""
    print("🧪 Testing GGUF Reader (Phase 2)")
    print("=" * 40)
    
    try:
        from gguf.reader import GGUFReader
        print("✅ GGUFReader imported")
        
        model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
        
        if not os.path.exists(model_path):
            print(f"❌ Model file not found: {model_path}")
            return
            
        print(f"🔍 Reading: {os.path.basename(model_path)}")
        
        with GGUFReader(model_path) as reader:
            reader.open()
            
            if not reader.validate():
                print("❌ GGUF validation failed")
                return
            
            print(f"✅ GGUF validation successful!")
            print(f"   - Tensors: {len(reader.tensors)}")
            print(f"   - Metadata: {len(reader.metadata)}")
            
            # Show first few tensors with their types
            print("\n📊 Sample Tensors:")
            for i, tensor in enumerate(reader.tensors[:10]):
                size_mb = tensor.size / (1024 * 1024)
                print(f"   {i+1:2d}. {tensor.name:<30} {str(tensor.dtype):<8} {str(tensor.shape):<20} {size_mb:6.2f}MB")
            
            # Key metadata
            print("\n🔑 Key Metadata:")
            key_keys = ['general.architecture', 'general.vocab_size', 'general.context_length', 
                       'general.file_type', 'tokenizer.ggml.model']
            for key in key_keys:
                if key in reader.metadata:
                    print(f"   - {key}: {reader.metadata[key]}")
                    
            print(f"\n✅ Phase 2 GGUF Reading: WORKING!")
            return True
                    
    except Exception as e:
        print(f"❌ GGUF reader failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_phase3_imports():
    """Test Phase 3.1 component imports"""
    print("\n🎯 Testing Phase 3.1 Component Imports")
    print("=" * 45)
    
    try:
        from core.model_with_weights import GGUFDequantizer, GGUFModelWithWeights
        print("✅ Phase 3.1 classes imported")
        
        # Test basic instantiation
        dequantizer = GGUFDequantizer()
        print("✅ GGUFDequantizer created")
        
        model = GGUFModelWithWeights()
        print("✅ GGUFModelWithWeights created")
        
        print("✅ Phase 3.1 Imports: WORKING!")
        return True
        
    except Exception as e:
        print(f"❌ Phase 3.1 imports failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    phase2_ok = test_gguf_only()
    phase3_ok = test_phase3_imports()
    
    print(f"\n📋 Summary:")
    print(f"   Phase 2 (GGUF Reading): {'✅ WORKING' if phase2_ok else '❌ FAILED'}")
    print(f"   Phase 3.1 (Real Weights): {'✅ READY' if phase3_ok else '❌ NEEDS FIX'}")
    
    if phase2_ok and not phase3_ok:
        print(f"\n🎯 Next Step: Fix Phase 3.1 import issues and test real model loading")