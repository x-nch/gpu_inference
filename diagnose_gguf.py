#!/usr/bin/env python3
"""
Quick GGUF file diagnostic to understand the reading issue
"""
import struct
import os

def diagnose_gguf(file_path: str):
    """Diagnose GGUF file structure"""
    print(f"🔍 Diagnosing GGUF file: {file_path}")
    print(f"   File size: {os.path.getsize(file_path):,} bytes ({os.path.getsize(file_path)/(1024*1024):.1f} MB)")
    
    try:
        with open(file_path, 'rb') as f:
            # Read magic number (4 bytes)
            magic = f.read(4)
            print(f"   Magic: {magic}")
            
            if magic != b'GGUF':
                print("❌ Invalid GGUF magic number")
                return False
            
            # Read version (4 bytes)
            version_bytes = f.read(4)
            if len(version_bytes) != 4:
                print("❌ Could not read version")
                return False
                
            version = struct.unpack('<I', version_bytes)[0]
            print(f"   Version: {version}")
            
            # Read tensor count (4 bytes)
            tensor_count_bytes = f.read(4)
            if len(tensor_count_bytes) != 4:
                print("❌ Could not read tensor count")
                return False
                
            tensor_count = struct.unpack('<I', tensor_count_bytes)[0]
            print(f"   Tensor count: {tensor_count:,}")
            
            # Read kv count (4 bytes)
            kv_count_bytes = f.read(4)
            if len(kv_count_bytes) != 4:
                print("❌ Could not read kv count")
                return False
                
            kv_count = struct.unpack('<I', kv_count_bytes)[0]
            print(f"   KV count: {kv_count:,}")
            
            print(f"✅ GGUF header looks valid")
            return True
            
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return False

def test_reading_issues():
    """Test what's causing the reading issues"""
    model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
    
    if not os.path.exists(model_path):
        print(f"❌ Model file not found: {model_path}")
        return
    
    # Basic file diagnosis
    diagnose_gguf(model_path)
    
    print("\n🔧 Testing GGUF reader...")
    
    # Add src to path
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
    
    try:
        from gguf.reader import GGUFReader
        
        with open(model_path, 'rb') as f:
            # Try to manually debug where the reader fails
            print("📖 Attempting to read with GGUFReader...")
            
            reader = GGUFReader(model_path)
            
            # Debug step by step
            print("   - Opening file...")
            reader.file = open(model_path, 'rb')
            
            print("   - Reading header...")
            magic = reader.file.read(4)
            version_data = reader.file.read(4)
            tensor_count_data = reader.file.read(4)
            kv_count_data = reader.file.read(4)
            
            if len(magic) == 4 and len(version_data) == 4 and len(tensor_count_data) == 4 and len(kv_count_data) == 4:
                print("   ✅ Header read successfully")
            else:
                print("   ❌ Header read failed")
                return
            
            print("   - Reading metadata...")
            reader._read_metadata()
            print(f"   ✅ Metadata read: {len(reader.metadata)} items")
            
            print("   - Reading tensor info...")
            reader._read_tensor_info()
            print(f"   ✅ Tensor info read: {len(reader.tensors)} tensors")
            
            print("✅ GGUFReader works!")
            
            # Show first few tensors
            for i, tensor in enumerate(reader.tensors[:5]):
                print(f"   {i+1}. {tensor.name} {tensor.shape}")
                
    except Exception as e:
        print(f"❌ GGUFReader failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import sys
    test_reading_issues()