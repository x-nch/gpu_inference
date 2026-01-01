"""
Hardware health check script
"""
import sys
import os
import json

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

def main():
    """Run hardware health check"""
    
    print("🔍 Hardware Health Check")
    print("=" * 40)
    
    try:
        from src.utils.hardware import detect_hardware
        from src.config.loader import load_config
        
        # Detect hardware
        print("📊 Detecting hardware...")
        hardware = detect_hardware()
        
        # Check GPU
        gpu = hardware["gpu"]
        print(f"\n🎮 GPU Information:")
        print(f"  CUDA Available: {gpu['cuda_available']}")
        if gpu['cuda_available']:
            print(f"  GPU Name: {gpu.get('gpu_name', 'Unknown')}")
            print(f"  GPU Count: {gpu['gpu_count']}")
            print(f"  VRAM Total: {gpu['vram_total']} MB")
            print(f"  VRAM Available: {gpu['vram_available']} MB")
            
            # Check VRAM requirements
            if gpu['vram_total'] < 4000:
                print("  ⚠️  Low VRAM - may limit model size")
            else:
                print("  ✅ Sufficient VRAM for Stable Code 3B")
        
        # Check system
        system = hardware["system"]
        print(f"\n💻 System Information:")
        print(f"  CPU Count: {system['cpu_count']}")
        print(f"  RAM Total: {system['memory_total'] / (1024**3):.1f} GB")
        print(f"  RAM Available: {system['memory_available'] / (1024**3):.1f} GB")
        print(f"  Platform: {system['platform']}")
        
        # Check configuration
        print(f"\n⚙️  Configuration:")
        try:
            config = load_config("hardware.json")
            print("  ✅ Hardware configuration loaded")
            
            required_vram = config["gpu"]["required_memory_mb"]
            if gpu['vram_total'] >= required_vram:
                print(f"  ✅ VRAM meets requirements ({required_vram}MB)")
            else:
                print(f"  ❌ VRAM below requirements ({required_vram}MB)")
                
        except Exception as e:
            print(f"  ⚠️  Configuration error: {e}")
        
        # Summary
        print(f"\n📋 Summary:")
        if gpu['cuda_available'] and gpu['vram_total'] >= 4000:
            print("  ✅ System ready for GPU inference")
        elif gpu['cuda_available']:
            print("  ⚠️  GPU available but limited VRAM")
        else:
            print("  ⚠️  CPU only mode")
            
        return 0
        
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())