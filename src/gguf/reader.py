"""
GGUF file format reader for Phase 1

This module implements reading and parsing of GGUF files.
"""
import struct
import os
from typing import Dict, Any, BinaryIO, List, Optional
from pathlib import Path

from .constants import (
    GGUF_MAGIC, GGUF_VERSION, GGUFType, GGUFHeader, GGUFKeyValue, 
    GGUFTensor, ALIGNMENT, GGUF_STRING_ENCODING, META_KEYS, FILE_TYPE_MAPPING
)

class GGUFReader:
    """Reader for GGUF model files"""
    
    def __init__(self, file_path: str):
        """Initialize GGUF reader"""
        self.file_path = Path(file_path)
        self.file: Optional[BinaryIO] = None
        self.header: Optional[GGUFHeader] = None
        self.metadata: Dict[str, Any] = {}
        self.tensors: List[GGUFTensor] = []
        self.tensor_data_start = 0
        
    def __enter__(self):
        """Context manager entry"""
        self.open()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
    
    def open(self) -> None:
        """Open GGUF file for reading"""
        if not self.file_path.exists():
            raise FileNotFoundError(f"GGUF file not found: {self.file_path}")
        
        self.file = open(self.file_path, 'rb')
        self._read_header()
        self._read_metadata()
        self._read_tensor_info()
        
    def close(self) -> None:
        """Close GGUF file"""
        if self.file:
            self.file.close()
            self.file = None
    
    def _read_value(self, gguf_type: GGUFType) -> Any:
        """Read a value of specified type from file"""
        if not self.file:
            raise ValueError("File not open")
        
        if gguf_type == GGUFType.UINT8:
            return struct.unpack('<B', self.file.read(1))[0]
        elif gguf_type == GGUFType.INT8:
            return struct.unpack('<b', self.file.read(1))[0]
        elif gguf_type == GGUFType.UINT16:
            return struct.unpack('<H', self.file.read(2))[0]
        elif gguf_type == GGUFType.INT16:
            return struct.unpack('<h', self.file.read(2))[0]
        elif gguf_type == GGUFType.UINT32:
            return struct.unpack('<I', self.file.read(4))[0]
        elif gguf_type == GGUFType.INT32:
            return struct.unpack('<i', self.file.read(4))[0]
        elif gguf_type == GGUFType.UINT64:
            return struct.unpack('<Q', self.file.read(8))[0]
        elif gguf_type == GGUFType.INT64:
            return struct.unpack('<q', self.file.read(8))[0]
        elif gguf_type == GGUFType.FLOAT32:
            return struct.unpack('<f', self.file.read(4))[0]
        elif gguf_type == GGUFType.FLOAT64:
            return struct.unpack('<d', self.file.read(8))[0]
        elif gguf_type == GGUFType.BOOL:
            return struct.unpack('<?', self.file.read(1))[0]
        elif gguf_type == GGUFType.STRING:
            length = struct.unpack('<I', self.file.read(4))[0]
            return self.file.read(length).decode(GGUF_STRING_ENCODING)
        elif gguf_type == GGUFType.ARRAY:
            length = struct.unpack('<I', self.file.read(4))[0]
            array_type = GGUFType(struct.unpack('<I', self.file.read(4))[0])
            return [self._read_value(array_type) for _ in range(length)]
        else:
            raise ValueError(f"Unsupported GGUF type: {gguf_type}")
    
    def _read_header(self) -> None:
        """Read GGUF file header"""
        if not self.file:
            raise ValueError("File not open")
        
        # Read magic
        magic = self.file.read(4)
        if magic != GGUF_MAGIC:
            raise ValueError(f"Invalid GGUF magic: {magic}")
        
        # Read version
        version = struct.unpack('<I', self.file.read(4))[0]
        if version != GGUF_VERSION:
            raise ValueError(f"Unsupported GGUF version: {version}")
        
        # Read tensor count and kv count
        tensor_count = struct.unpack('<I', self.file.read(4))[0]
        kv_count = struct.unpack('<I', self.file.read(4))[0]
        
        self.header = GGUFHeader(magic, version, tensor_count, kv_count)
    
    def _read_metadata(self) -> None:
        """Read key-value metadata"""
        if not self.header or not self.file:
            raise ValueError("Header not read")
        
        for _ in range(self.header.kv_count):
            # Read key
            key_length = struct.unpack('<I', self.file.read(4))[0]
            key = self.file.read(key_length).decode(GGUF_STRING_ENCODING)
            
            # Read value type
            value_type = GGUFType(struct.unpack('<I', self.file.read(4))[0])
            
            # Read value
            value = self._read_value(value_type)
            
            # Store metadata
            self.metadata[key] = value
    
    def _read_tensor_info(self) -> None:
        """Read tensor information (not data yet)"""
        if not self.header or not self.file:
            raise ValueError("Header not read")
        
        # Remember start of tensor data
        current_pos = self.file.tell()
        
        for _ in range(self.header.tensor_count):
            # Read tensor name
            name_length = struct.unpack('<I', self.file.read(4))[0]
            name = self.file.read(name_length).decode(GGUF_STRING_ENCODING)
            
            # Read number of dimensions
            n_dims = struct.unpack('<I', self.file.read(4))[0]
            
            # Read shape
            shape = []
            for _ in range(n_dims):
                dim_len = struct.unpack('<I', self.file.read(4))[0]
                shape.append(dim_len)
            
            # Read data type and offset
            dtype = GGUFType(struct.unpack('<I', self.file.read(4))[0])
            offset = struct.unpack('<Q', self.file.read(8))[0]
            
            # Calculate tensor size (will be loaded later)
            self.file.seek(0, os.SEEK_END)
            file_size = self.file.tell()
            self.file.seek(current_pos + 24 + name_length + n_dims * 4 + 12)
            
            # Estimate size based on dtype and shape
            size = self._estimate_tensor_size(dtype, shape)
            
            tensor = GGUFTensor(name, n_dims, shape, dtype, offset, size)
            self.tensors.append(tensor)
            
            # Update position
            current_pos = self.file.tell()
        
        # Set tensor data start position (after alignment)
        self.tensor_data_start = ((current_pos + ALIGNMENT - 1) // ALIGNMENT) * ALIGNMENT
        self.file.seek(self.tensor_data_start)
    
    def _estimate_tensor_size(self, dtype: GGUFType, shape: List[int]) -> int:
        """Estimate tensor size based on type and shape"""
        total_elements = 1
        for dim in shape:
            total_elements *= dim
        
        # Simple size estimation for Phase 1
        if dtype == GGUFType.FLOAT32:
            return total_elements * 4
        # FLOAT16 not supported in GGUF, skip for now
        elif dtype == GGUFType.Q4_0:
            # Q4_0: 2 bytes scale + 2 bytes min + weights/2
            blocks_32 = (total_elements + 31) // 32
            return blocks_32 * 18  # 16 + 2 for scale/min
        elif dtype == GGUFType.Q4_K:
            # Q4_K: More complex, estimate conservatively
            blocks_256 = (total_elements + 255) // 256
            return blocks_256 * 144  # Conservative estimate
        else:
            # Conservative fallback
            return total_elements * 4
    
    def get_tensor_info(self, name: str) -> Optional[GGUFTensor]:
        """Get tensor information by name"""
        for tensor in self.tensors:
            if tensor.name == name:
                return tensor
        return None
    
    def read_tensor_data(self, tensor: GGUFTensor) -> bytes:
        """Read raw tensor data"""
        if not self.file:
            raise ValueError("File not open")
        
        # Seek to tensor position
        self.file.seek(self.tensor_data_start + tensor.offset)
        
        # Read tensor data
        return self.file.read(tensor.size)
    
    def get_metadata_value(self, key: str, default: Any = None) -> Any:
        """Get metadata value by key"""
        return self.metadata.get(key, default)
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get basic model information"""
        info = {
            'architecture': self.get_metadata_value('general.architecture', 'unknown'),
            'vocab_size': self.get_metadata_value('general.vocab_size', 0),
            'context_length': self.get_metadata_value('general.context_length', 0),
            'file_type': FILE_TYPE_MAPPING.get(
                self.get_metadata_value('general.file_type', 0), 'unknown'
            ),
            'tensor_count': len(self.tensors),
            'file_size': self.file_path.stat().st_size if self.file_path.exists() else 0
        }
        
        return info
    
    def validate(self) -> bool:
        """Validate GGUF file integrity"""
        if not self.header:
            return False
        
        if self.header.magic != GGUF_MAGIC:
            return False
        
        if self.header.version != GGUF_VERSION:
            return False
        
        # Basic metadata validation (more lenient for testing)
        # For Phase 1, just check that we have some metadata
        if len(self.metadata) == 0:
            return False
        
        return True