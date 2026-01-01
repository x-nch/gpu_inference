#!/usr/bin/env python3
"""
Simple test to validate Phase 2 implementation and prepare for Phase 3.1
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from monitoring.logger import get_logger
from gguf.reader import GGUFReader
from core.model_loader import ModelLoader
from api.server import create_app

def test_phase2_status():
    """Test current Phase 2 implementation status"""
    logger = get_logger("phase2_test", "test")
    
    print("🧪 Testing Phase 2 Implementation Status")
    print("=" * 50)
    
    # Test 1: Configuration loading
    try:
        from config.loader import ConfigLoader
        config = ConfigLoader()
        print(f"✅ Configuration loaded: {config.server_config['host']}:{config.server_config['port']}")
    except Exception as e:
        print(f"❌ Configuration failed: {e}")
    
    # Test 2: GGUF reader
    try:
        model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
        if os.path.exists(model_path):
            with GGUFReader(model_path) as reader:
                reader.open()
                if reader.validate():
                    print(f"✅ GGUF reader works: {len(reader.tensors)} tensors found")
                else:
                    print("❌ GGUF validation failed")
        else:
            print(f"⚠️  Model file not found: {model_path}")
    except Exception as e:
        print(f"❌ GGUF reader failed: {e}")
    
    # Test 3: Model loader
    try:
        loader = ModelLoader()
        print(f"✅ Model loader created: {loader.get_loaded_model()}")
    except Exception as e:
        print(f"❌ Model loader failed: {e}")
    
    # Test 4: Flask app
    try:
        app = create_app()
        print(f"✅ Flask app created: {app.debug}")
    except Exception as e:
        print(f"❌ Flask app failed: {e}")
    
    # Test 5: Phase 3.1 preparation
    print("\n🎯 Phase 3.1 Preparation Status:")
    
    try:
        from core.model_with_weights import GGUFDequantizer, GGUFModelWithWeights
        print("✅ GGUFDequantizer class imported")
        
        dequantizer = GGUFDequantizer()
        print("✅ GGUFDequantizer instance created")
        
        model = GGUFModelWithWeights()
        print("✅ GGUFModelWithWeights instance created")
        
    except Exception as e:
        print(f"❌ Phase 3.1 classes failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n🚀 Next Steps for Phase 3.1:")
    print("1. Fix import issues in model_with_weights.py")
    print("2. Test real tensor loading from Stable Code 3B")
    print("3. Implement basic dequantization")
    print("4. Integrate with inference engine")
    print("5. Test GPU memory utilization")

if __name__ == "__main__":
    test_phase2_status()