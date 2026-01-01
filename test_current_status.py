#!/usr/bin/env python3
"""
Quick test to verify Phase 2 working status before Phase 3.1
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_working_phase2():
    """Test the working Phase 2 implementation"""
    print("🧪 Testing Phase 2 Working Implementation")
    print("=" * 50)
    
    # Test 1: Basic imports that we know work
    try:
        from monitoring.logger import get_logger
        logger = get_logger("test", "test")
        print("✅ Logger import works")
    except Exception as e:
        print(f"❌ Logger failed: {e}")
        return
    
    # Test 2: GGUF reader (which we know works)
    try:
        from gguf.reader import GGUFReader
        model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
        
        if not os.path.exists(model_path):
            print(f"⚠️  Model file not found: {model_path}")
            return
            
        print(f"🔍 Testing GGUF reader with: {model_path}")
        
        with GGUFReader(model_path) as reader:
            reader.open()
            
            if not reader.validate():
                print("❌ GGUF validation failed")
                return
            
            print(f"✅ GGUF reader works!")
            print(f"   - Tensors found: {len(reader.tensors)}")
            print(f"   - Metadata keys: {len(reader.metadata)}")
            
            # Show sample tensors
            for i, tensor in enumerate(reader.tensors[:5]):
                print(f"   - Tensor {i+1}: {tensor.name} ({tensor.dtype.name}) {tensor.shape}")
            
            # Show key metadata
            key_metadata = ['general.architecture', 'general.vocab_size', 'general.context_length']
            for key in key_metadata:
                if key in reader.metadata:
                    print(f"   - {key}: {reader.metadata[key]}")
                    
    except Exception as e:
        print(f"❌ GGUF reader failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Test 3: Try to import Phase 3.1 components
    print("\n🎯 Testing Phase 3.1 Components:")
    
    try:
        from core.model_with_weights import GGUFDequantizer, GGUFModelWithWeights
        print("✅ Phase 3.1 classes imported successfully")
        
        # Test dequantizer creation
        dequantizer = GGUFDequantizer()
        print("✅ GGUFDequantizer created")
        
        # Test model with weights creation
        model = GGUFModelWithWeights()
        print("✅ GGUFModelWithWeights created")
        
        # Test loading weights (this might fail but we want to see the error)
        print("\n🔧 Testing weight loading...")
        success = model.load_weights(model_path)
        if success:
            print(f"✅ Weights loaded! {len(model.tensors)} tensors")
            
            # Show sample tensor info
            for name in list(model.tensors.keys())[:3]:
                tensor_info = model.get_tensor_info(name)
                if tensor_info:
                    print(f"   - {name}: {tensor_info['shape']} ({tensor_info['size_mb']:.2f}MB)")
        else:
            print("⚠️  Weight loading failed (expected for now)")
            
    except Exception as e:
        print(f"❌ Phase 3.1 components failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n🚀 Status Summary:")
    print("✅ Phase 2: GGUF reading works")
    print("🔄 Phase 3.1: Real model loading in progress")
    print("🎯 Next: Fix dequantization and integrate with inference")

if __name__ == "__main__":
    test_working_phase2()