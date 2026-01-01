"""
Hardware detection utilities for Phase 0

Detects GPU availability and system capabilities.
"""
import subprocess
import sys
from typing import Dict, Any, Optional

def detect_cuda() -> bool:
    """Check if CUDA is available"""
    try:
        result = subprocess.run(
            [sys.executable, "-c", "import torch; print(torch.cuda.is_available())"],
            capture_output=True, text=True, timeout=10
        )
        return "True" in result.stdout.strip()
    except Exception:
        return False

def detect_gpu_info() -> Dict[str, Any]:
    """Detect GPU information"""
    gpu_info = {
        "cuda_available": False,
        "gpu_count": 0,
        "gpu_name": None,
        "vram_total": 0,
        "vram_available": 0
    }
    
    if not detect_cuda():
        return gpu_info
    
    try:
        # Try to get GPU info using nvidia-smi
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,memory.free", 
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10
        )
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            if lines and lines[0]:
                parts = lines[0].split(', ')
                if len(parts) >= 3:
                    gpu_info.update({
                        "cuda_available": True,
                        "gpu_count": len(lines),
                        "gpu_name": parts[0].strip(),
                        "vram_total": int(parts[1].strip()),
                        "vram_available": int(parts[2].strip())
                    })
    except Exception as e:
        print(f"Warning: Could not get detailed GPU info: {e}")
        gpu_info["cuda_available"] = True
    
    return gpu_info

def detect_system_info() -> Dict[str, Any]:
    """Detect basic system information"""
    import psutil
    
    return {
        "cpu_count": psutil.cpu_count(),
        "memory_total": psutil.virtual_memory().total,
        "memory_available": psutil.virtual_memory().available,
        "platform": sys.platform
    }

def detect_hardware() -> Dict[str, Any]:
    """Complete hardware detection"""
    return {
        "gpu": detect_gpu_info(),
        "system": detect_system_info()
    }