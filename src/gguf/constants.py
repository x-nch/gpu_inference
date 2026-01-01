"""
GGUF format constants and data structures

This module contains the core constants and type definitions for reading GGUF files.
"""
import struct
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import IntEnum

# GGUF Magic and Version
GGUF_MAGIC = b'GGUF'
GGUF_VERSION = 3  # Current supported version

# Data types used in GGUF
class GGUFType(IntEnum):
    """Data types used in GGUF files"""
    UINT8 = 0
    INT8 = 1
    UINT16 = 2
    INT16 = 3
    UINT32 = 4
    INT32 = 5
    FLOAT32 = 6
    BOOL = 7
    STRING = 8
    ARRAY = 9
    UINT64 = 10
    INT64 = 11
    FLOAT64 = 12
    Q4_0 = 16
    Q4_1 = 17
    Q5_0 = 32
    Q5_1 = 33
    Q8_0 = 34
    Q2_K = 36
    Q3_K = 37
    Q4_K = 38
    Q5_K = 39
    Q6_K = 40
    Q8_K = 41

# Quantization type information
QUANT_SIZES = {
    GGUFType.Q4_0: (4, 32, 2),   # block_size, super_block_size, type_size
    GGUFType.Q4_1: (4, 32, 2),
    GGUFType.Q5_0: (5, 32, 2),
    GGUFType.Q5_1: (5, 32, 2),
    GGUFType.Q8_0: (8, 32, 4),
    GGUFType.Q2_K: (2, 256, 2),
    GGUFType.Q3_K: (3, 256, 2),
    GGUFType.Q4_K: (4, 256, 2),
    GGUFType.Q5_K: (5, 256, 2),
    GGUFType.Q6_K: (6, 256, 4),
    GGUFType.Q8_K: (8, 256, 4),
}

@dataclass
class GGUFHeader:
    """GGUF file header structure"""
    magic: bytes
    version: int
    tensor_count: int
    kv_count: int

@dataclass
class GGUFKeyValue:
    """Key-value pair from GGUF metadata"""
    key: str
    value: Any
    type: GGUFType

@dataclass
class GGUFTensor:
    """Tensor information from GGUF file"""
    name: str
    n_dims: int
    shape: List[int]
    dtype: GGUFType
    offset: int
    size: int
    
    def total_elements(self) -> int:
        """Total number of elements in this tensor"""
        result = 1
        for dim in self.shape:
            result *= dim
        return result

# String encoding for GGUF
GGUF_STRING_ENCODING = 'utf-8'

# Common metadata keys
META_KEYS = {
    'general.architecture': 'arch',
    'general.vocab_size': 'vocab_size', 
    'general.context_length': 'context_length',
    'general.embedding_length': 'embedding_length',
    'general.feed_forward_length': 'feed_forward_length',
    'general.block_count': 'block_count',
    'general.head_count': 'head_count',
    'general.layer_norm_epsilon': 'layer_norm_epsilon',
    'general.file_type': 'file_type',
    'tokenizer.ggml.model': 'tokenizer_model',
    'tokenizer.ggml.tokens': 'tokens',
    'tokenizer.ggml.token_type': 'token_types',
}

# File type mapping
FILE_TYPE_MAPPING = {
    0: "ALL_F32",
    1: "MOSTLY_F16", 
    2: "MOSTLY_Q4_0",
    3: "MOSTLY_Q4_1",
    4: "MOSTLY_Q5_0",
    5: "MOSTLY_Q5_1",
    6: "MOSTLY_Q8_0",
    7: "MOSTLY_Q8_1",
    8: "MOSTLY_Q2_K",
    9: "MOSTLY_Q3_K_S",
    10: "MOSTLY_Q3_K_M",
    11: "MOSTLY_Q3_K_L",
    12: "MOSTLY_Q4_K_S",
    13: "MOSTLY_Q4_K_M",
    14: "MOSTLY_Q5_K_S",
    15: "MOSTLY_Q5_K_M",
    16: "MOSTLY_Q6_K",
    17: "MOSTLY_Q8_K",
    18: "MOSTLY_IQ2_XXS",
    19: "MOSTLY_IQ2_XS",
    20: "MOSTLY_IQ2_S",
    21: "MOSTLY_IQ3_XXS",
    22: "MOSTLY_IQ3_S",
    23: "MOSTLY_IQ3_M",
    24: "MOSTLY_IQ2_S",
    25: "MOSTLY_IQ3_XXS",
    26: "MOSTLY_IQ1_S",
    27: "MOSTLY_IQ4_NL",
}

# Alignment constants
ALIGNMENT = 32  # Alignment for tensor data

def get_quant_info(gguf_type: GGUFType) -> Optional[tuple]:
    """Get quantization information for a given type"""
    return QUANT_SIZES.get(gguf_type)