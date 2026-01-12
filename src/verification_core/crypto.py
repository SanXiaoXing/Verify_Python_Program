"""加密与编码工具模块。

提供与参考脚本一致的变体Base64编码/解码，以及按字节的异或加密/解密。

函数注释遵循Google Python风格，便于后续维护与集成。
"""

from typing import Union

# 类型别名，兼容旧版python
BytesLike = Union[bytes, bytearray]

_VARIANT_BASE64_TABLE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/="
_VARIANT_BASE64_DICT = {i: _VARIANT_BASE64_TABLE[i] for i in range(len(_VARIANT_BASE64_TABLE))}
_VARIANT_BASE64_REVERSE_DICT = { _VARIANT_BASE64_TABLE[i]: i for i in range(len(_VARIANT_BASE64_TABLE)) }


def variant_b64_encode(bs: bytes) -> bytes:
    """使用参考实现的变体Base64进行编码。

    Args:
        bs: 原始字节序列。

    Returns:
        编码后的字节序列（ASCII范围）。
    """
    data = bytes(bs)
    result = b""
    blocks_count, left_bytes = divmod(len(data), 3)

    for i in range(blocks_count):
        coding_int = int.from_bytes(data[3 * i:3 * i + 3], "little")
        block = _VARIANT_BASE64_DICT[coding_int & 0x3F]
        block += _VARIANT_BASE64_DICT[(coding_int >> 6) & 0x3F]
        block += _VARIANT_BASE64_DICT[(coding_int >> 12) & 0x3F]
        block += _VARIANT_BASE64_DICT[(coding_int >> 18) & 0x3F]
        result += block.encode()

    if left_bytes == 0:
        return result
    elif left_bytes == 1:
        coding_int = int.from_bytes(data[3 * blocks_count:], "little")
        block = _VARIANT_BASE64_DICT[coding_int & 0x3F]
        block += _VARIANT_BASE64_DICT[(coding_int >> 6) & 0x3F]
        result += block.encode()
        return result
    else:
        coding_int = int.from_bytes(data[3 * blocks_count:], "little")
        block = _VARIANT_BASE64_DICT[coding_int & 0x3F]
        block += _VARIANT_BASE64_DICT[(coding_int >> 6) & 0x3F]
        block += _VARIANT_BASE64_DICT[(coding_int >> 12) & 0x3F]
        result += block.encode()
        return result


def variant_b64_decode(s: str) -> bytes:
    """使用参考实现的变体Base64进行解码。

    Args:
        s: 编码后的字符串。

    Returns:
        原始字节序列。

    Raises:
        ValueError: 当输入长度不满足该变体规则时。
    """
    result = b""
    blocks_count, left_bytes = divmod(len(s), 4)

    for i in range(blocks_count):
        block = _VARIANT_BASE64_REVERSE_DICT[s[4 * i]]
        block += _VARIANT_BASE64_REVERSE_DICT[s[4 * i + 1]] << 6
        block += _VARIANT_BASE64_REVERSE_DICT[s[4 * i + 2]] << 12
        block += _VARIANT_BASE64_REVERSE_DICT[s[4 * i + 3]] << 18
        result += block.to_bytes(3, "little")

    if left_bytes == 0:
        return result
    elif left_bytes == 2:
        block = _VARIANT_BASE64_REVERSE_DICT[s[4 * blocks_count]]
        block += _VARIANT_BASE64_REVERSE_DICT[s[4 * blocks_count + 1]] << 6
        result += block.to_bytes(1, "little")
        return result
    elif left_bytes == 3:
        block = _VARIANT_BASE64_REVERSE_DICT[s[4 * blocks_count]]
        block += _VARIANT_BASE64_REVERSE_DICT[s[4 * blocks_count + 1]] << 6
        block += _VARIANT_BASE64_REVERSE_DICT[s[4 * blocks_count + 2]] << 12
        result += block.to_bytes(2, "little")
        return result
    else:
        raise ValueError("Invalid encoding.")


def encrypt_bytes(key: int, bs: bytes) -> bytes:
    """按参考算法进行逐字节异或加密。

    与参考脚本相同的状态更新规则，保证生成的密文一致。

    Args:
        key: 初始密钥整数。
        bs: 待加密的字节序列。

    Returns:
        加密后的字节序列。
    """
    data = bytes(bs)
    result = bytearray()
    for i in range(len(data)):
        result.append(data[i] ^ ((key >> 8) & 0xFF))
        key = (result[-1] & key) | 0x482D
    return bytes(result)


def decrypt_bytes(key: int, bs: bytes) -> bytes:
    """按参考算法进行逐字节异或解密。

    Args:
        key: 初始密钥整数。
        bs: 待解密的字节序列。

    Returns:
        解密后的字节序列。
    """
    data = bytes(bs)
    result = bytearray()
    for i in range(len(data)):
        result.append(data[i] ^ ((key >> 8) & 0xFF))
        key = (data[i] & key) | 0x482D
    return bytes(result)


# 默认密钥与参考脚本保持一致
DEFAULT_KEY = 0x787
