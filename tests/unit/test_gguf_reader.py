"""
Tests for GGUF format reader
"""
import pytest
import tempfile
import struct
import os
from pathlib import Path

# These tests will be enhanced when we have actual GGUF files
# For now, test basic functionality and error handling

from src.gguf.reader import GGUFReader
from src.gguf.constants import GGUF_MAGIC, GGUF_VERSION, GGUFType

def test_gguf_reader_invalid_file():
    """Test reader with non-existent file"""
    reader = GGUFReader("nonexistent.gguf")
    with pytest.raises(FileNotFoundError):
        reader.open()

def test_gguf_reader_invalid_magic():
    """Test reader with invalid magic bytes"""
    with tempfile.NamedTemporaryFile(suffix='.gguf', delete=False) as f:
        # Write invalid magic
        f.write(b'INVALID')
        f.flush()
        
        try:
            reader = GGUFReader(f.name)
            reader.open()
            assert False, "Should have failed with invalid magic"
        except ValueError as e:
            assert "Invalid GGUF magic" in str(e)
        finally:
            os.unlink(f.name)

def test_gguf_reader_minimal_header():
    """Test reading minimal valid header"""
    with tempfile.NamedTemporaryFile(suffix='.gguf', delete=False) as f:
        # Write minimal valid header
        f.write(GGUF_MAGIC)  # Magic
        f.write(struct.pack('<I', GGUF_VERSION))  # Version
        f.write(struct.pack('<I', 0))  # Tensor count
        f.write(struct.pack('<I', 0))  # KV count
        f.flush()
        
        try:
            reader = GGUFReader(f.name)
            reader.open()
            
            assert reader.header.magic == GGUF_MAGIC
            assert reader.header.version == GGUF_VERSION
            assert reader.header.tensor_count == 0
            assert reader.header.kv_count == 0
            
        finally:
            os.unlink(f.name)

def test_metadata_access():
    """Test metadata access methods"""
    # This test will be enhanced with actual GGUF files
    reader = GGUFReader("dummy.gguf")  # Won't actually open
    
    # Test default value
    assert reader.get_metadata_value("test_key", "default") == "default"

def test_model_info_structure():
    """Test model info structure"""
    # This test will be enhanced with actual GGUF files
    reader = GGUFReader("dummy.gguf")
    
    # Test default info structure
    info = reader.get_model_info()
    assert 'architecture' in info
    assert 'vocab_size' in info
    assert 'context_length' in info
    assert 'file_type' in info
    assert 'tensor_count' in info

def test_validate_without_open():
    """Test validation without opening file"""
    reader = GGUFReader("dummy.gguf")
    assert not reader.validate()  # Should fail without open file