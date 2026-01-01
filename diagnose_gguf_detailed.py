#!/usr/bin/env python3
"""
Comprehensive GGUF file diagnostic to find the exact reading issue
"""
import struct
import os

def diagnose_gguf_detailed(file_path: str):
    """Detailed GGUF file structure analysis"""
    print(f"🔍 Detailed GGUF Analysis: {os.path.basename(file_path)}")
    print("=" * 60)
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    file_size = os.path.getsize(file_path)
    print(f"📁 File Size: {file_size:,} bytes ({file_size/(1024*1024):.1f} MB)")
    
    with open(file_path, 'rb') as f:
        pos = 0
        
        # 1. Header (16 bytes)
        print("\n📖 Reading Header (16 bytes):")
        magic = f.read(4)
        pos += 4
        print(f"   Position {pos}: Magic = {magic}")
        
        if magic != b'GGUF':
            print("❌ Invalid GGUF magic!")
            return
        
        version_bytes = f.read(4)
        pos += 4
        version = struct.unpack('<I', version_bytes)[0]
        print(f"   Position {pos}: Version = {version}")
        
        tensor_count_bytes = f.read(4)
        pos += 4
        tensor_count = struct.unpack('<I', tensor_count_bytes)[0]
        print(f"   Position {pos}: Tensor Count = {tensor_count:,}")
        
        kv_count_bytes = f.read(4)
        pos += 4
        kv_count = struct.unpack('<I', kv_count_bytes)[0]
        print(f"   Position {pos}: KV Count = {kv_count}")
        
        print(f"✅ Header complete at position {pos}")
        
        # 2. Metadata section
        if kv_count > 0:
            print(f"\n📚 Reading Metadata ({kv_count} entries):")
            for i in range(kv_count):
                if pos >= file_size:
                    print(f"❌ EOF reached at metadata entry {i}")
                    return
                
                print(f"   Metadata Entry {i+1}:")
                
                # Key length
                key_len_bytes = f.read(4)
                if len(key_len_bytes) < 4:
                    print(f"❌ Can't read key length at pos {pos}")
                    return
                pos += 4
                key_len = struct.unpack('<I', key_len_bytes)[0]
                print(f"     Position {pos}: Key length = {key_len}")
                
                # Key
                key_bytes = f.read(key_len)
                if len(key_bytes) < key_len:
                    print(f"❌ Can't read key at pos {pos}")
                    return
                pos += key_len
                key = key_bytes.decode('utf-8', errors='ignore')
                print(f"     Position {pos}: Key = '{key}'")
                
                # Value type
                val_type_bytes = f.read(4)
                if len(val_type_bytes) < 4:
                    print(f"❌ Can't read value type at pos {pos}")
                    return
                pos += 4
                val_type = struct.unpack('<I', val_type_bytes)[0]
                print(f"     Position {pos}: Value type = {val_type}")
                
                # Skip value (for now)
                # This is where we'd need to properly parse the value
                # For simplicity, let's skip a reasonable amount
                f.seek(pos + 8)  # Skip ~8 bytes for value
                pos = f.tell()
        else:
            print(f"\n📚 No metadata entries (kv_count = 0)")
        
        print(f"✅ Metadata complete at position {pos}")
        
        # 3. Tensor info section
        if tensor_count > 0:
            print(f"\n🔧 Reading Tensor Info ({tensor_count} entries):")
            
            for i in range(min(tensor_count, 10)):  # Show first 10
                if pos >= file_size:
                    print(f"❌ EOF reached at tensor entry {i}")
                    return
                
                print(f"   Tensor Entry {i+1}:")
                
                # Name length
                name_len_bytes = f.read(4)
                if len(name_len_bytes) < 4:
                    print(f"❌ Can't read name length at pos {pos}")
                    return
                pos += 4
                name_len = struct.unpack('<I', name_len_bytes)[0]
                print(f"     Position {pos}: Name length = {name_len}")
                
                # Name
                name_bytes = f.read(name_len)
                if len(name_bytes) < name_len:
                    print(f"❌ Can't read name at pos {pos}")
                    return
                pos += name_len
                name = name_bytes.decode('utf-8', errors='ignore')
                print(f"     Position {pos}: Name = '{name}'")
                
                # Number of dimensions
                n_dims_bytes = f.read(4)
                if len(n_dims_bytes) < 4:
                    print(f"❌ Can't read n_dims at pos {pos}")
                    return
                pos += 4
                n_dims = struct.unpack('<I', n_dims_bytes)[0]
                print(f"     Position {pos}: Dimensions = {n_dims}")
                
                # Shape
                shape = []
                for j in range(n_dims):
                    dim_bytes = f.read(4)
                    if len(dim_bytes) < 4:
                        print(f"❌ Can't read dimension {j} at pos {pos}")
                        return
                    pos += 4
                    dim = struct.unpack('<I', dim_bytes)[0]
                    shape.append(dim)
                print(f"     Position {pos}: Shape = {shape}")
                
                # Data type
                dtype_bytes = f.read(4)
                if len(dtype_bytes) < 4:
                    print(f"❌ Can't read dtype at pos {pos}")
                    return
                pos += 4
                dtype = struct.unpack('<I', dtype_bytes)[0]
                print(f"     Position {pos}: Data type = {dtype}")
                
                # Offset
                offset_bytes = f.read(8)
                if len(offset_bytes) < 8:
                    print(f"❌ Can't read offset at pos {pos}")
                    return
                pos += 8
                offset = struct.unpack('<Q', offset_bytes)[0]
                print(f"     Position {pos}: Offset = {offset}")
                
                print(f"     ✅ Tensor {i+1} complete: {name} {shape}")
                
                if i >= 9:  # Only show first 10
                    print(f"     ... (and {tensor_count - 10} more tensors)")
                    break
        
        print(f"\n✅ Analysis complete at position {pos} of {file_size}")
        print(f"   Remaining bytes: {file_size - pos:,}")

if __name__ == "__main__":
    model_path = "models/stable-code-3b/stable-code-3b.Q4_K_M.gguf"
    diagnose_gguf_detailed(model_path)