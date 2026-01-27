"""Verification Core SDK.

提供机器指纹采集、加密、License生成与校验的核心功能。
"""

from .license import (
    LicenseData,
    encode_license,
    decode_license,
    write_license_file,
    validate_current_machine,
    validate_current_machine_with_version,
    verify,
)
from .fingerprint import compute_fingerprint
from .crypto import encrypt_bytes, decrypt_bytes

__version__ = "1.0.0"
