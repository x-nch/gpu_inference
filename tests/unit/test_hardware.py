"""
Tests for hardware detection functionality
"""
from src.utils.hardware import detect_cuda, detect_gpu_info, detect_hardware

def test_detect_cuda():
    """Test CUDA detection"""
    result = detect_cuda()
    assert isinstance(result, bool)
    print(f"CUDA available: {result}")

def test_detect_gpu_info():
    """Test GPU info detection"""
    gpu_info = detect_gpu_info()
    
    assert isinstance(gpu_info, dict)
    assert "cuda_available" in gpu_info
    assert "gpu_count" in gpu_info
    assert "gpu_name" in gpu_info
    assert "vram_total" in gpu_info
    assert "vram_available" in gpu_info
    
    print(f"GPU Info: {gpu_info}")

def test_detect_hardware():
    """Test complete hardware detection"""
    hardware = detect_hardware()
    
    assert isinstance(hardware, dict)
    assert "gpu" in hardware
    assert "system" in hardware
    
    # Test GPU section
    gpu = hardware["gpu"]
    assert isinstance(gpu, dict)
    
    # Test system section
    system = hardware["system"]
    assert isinstance(system, dict)
    assert "cpu_count" in system
    assert "memory_total" in system
    
    print(f"Complete Hardware Info: {hardware}")