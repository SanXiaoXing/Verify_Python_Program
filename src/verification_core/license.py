"""License生成与校验模块。

定义授权结构、生成规则与校验流程。授权内容参考tests/keygen.py的格式与加密方案，
在版本字段后加入机器指纹字段，并使用自定义后缀文件独立分发。

文件仅保存编码后的授权字符串，便于打包后的exe直接读取验证。
"""

import os

from .crypto import variant_b64_encode, variant_b64_decode, encrypt_bytes, decrypt_bytes, DEFAULT_KEY
from .fingerprint import compute_fingerprint


class LicenseData:
    """授权数据结构。

    Attributes:
        license_type: 授权类型（1-专业版，3-教育版，4-个人版）。
        user_name: 授权用户名称。
        major: 主版本号。
        minor: 次版本号。
        fingerprint: 绑定的机器指纹（hex字符串）。
        seats: 授权数量（默认1）。
        no_games: 可选标志位（与参考格式对齐，默认0）。
        no_plugins: 可选标志位（与参考格式对齐，默认0）。
    """

    def __init__(
        self,
        license_type: int,
        user_name: str,
        major: int,
        minor: int,
        fingerprint: str,
        seats: int = 1,
        no_games: int = 0,
        no_plugins: int = 0,
    ):
        """初始化授权数据。

        Args:
            license_type: 授权类型（1-专业版，3-教育版，4-个人版）。
            user_name: 授权用户名称。
            major: 主版本号。
            minor: 次版本号。
            fingerprint: 绑定的机器指纹（hex字符串）。
            seats: 授权数量（默认1）。
            no_games: 可选标志位（与参考格式对齐，默认0）。
            no_plugins: 可选标志位（与参考格式对齐，默认0）。
        """
        self.license_type = license_type
        self.user_name = user_name
        self.major = major
        self.minor = minor
        self.fingerprint = fingerprint
        self.seats = seats
        self.no_games = no_games
        self.no_plugins = no_plugins


def _serialize_license(data: LicenseData) -> str:
    """序列化授权为参考样式的明文字符串。

    授权明文参考tests/keygen.py，字段顺序调整为：
    Type#User|MajorMinor#Fingerprint#Seats#Major#Minor#Minor#0#NoGames#NoPlugins#

    Args:
        data: 授权数据。

    Returns:
        授权明文字符串。
    """
    s = "%d#%s|%d%d#%s#%d#%d3%d6%d#%d#%d#%d#" % (
        data.license_type,
        data.user_name,
        data.major,
        data.minor,
        data.fingerprint,
        data.seats,
        data.major,
        data.minor,
        data.minor,
        0,
        data.no_games,
        data.no_plugins,
    )
    return s


def _deserialize_license(plain: str) -> LicenseData:
    """反序列化授权明文为结构。

    Args:
        plain: 授权明文字符串。

    Returns:
        解析得到的LicenseData。

    Raises:
        ValueError: 当格式不符合约定时。
    """
    parts = plain.strip("#").split("#")
    if len(parts) < 8:
        raise ValueError("license format error")
    # parts: [Type, User|MajorMinor, Fingerprint, Seats, Major3Minor6Minor, 0, NoGames, NoPlugins]
    lic_type = int(parts[0])
    user_and_version = parts[1]
    fingerprint = parts[2]
    seats = int(parts[3])
    # 解析User与Version
    if "|" not in user_and_version:
        raise ValueError("user/version field error")
    user_name, version_compact = user_and_version.split("|", 1)
    if len(version_compact) < 2:
        raise ValueError("version field error")
    major = int(version_compact[0])
    minor = int(version_compact[1])
    # 其余标志位
    no_games = int(parts[6]) if len(parts) > 6 else 0
    no_plugins = int(parts[7]) if len(parts) > 7 else 0
    return LicenseData(
        license_type=lic_type,
        user_name=user_name,
        major=major,
        minor=minor,
        fingerprint=fingerprint,
        seats=seats,
        no_games=no_games,
        no_plugins=no_plugins,
    )


def encode_license(data: LicenseData, key: int = DEFAULT_KEY) -> str:
    """将授权结构编码为密文字符串。

    先进行加密，再使用变体Base64编码，最终返回可写入文件的ASCII字符串。

    Args:
        data: 授权数据。
        key: 加密初始密钥。

    Returns:
        授权密文字符串。
    """
    plain = _serialize_license(data).encode("utf-8")
    encrypted = encrypt_bytes(key, plain)
    encoded = variant_b64_encode(encrypted).decode("ascii")
    return encoded


def decode_license(encoded: str, key: int = DEFAULT_KEY) -> LicenseData:
    """将授权密文字符串解码为授权结构。

    Args:
        encoded: 授权密文字符串。
        key: 加密初始密钥。

    Returns:
        解码得到的LicenseData。
    """
    decrypted = decrypt_bytes(key, variant_b64_decode(encoded))
    plain = decrypted.decode("utf-8", errors="ignore")
    return _deserialize_license(plain)


def write_license_file(data: LicenseData, path: str) -> None:
    """写出授权文件。

    仅写入密文字符串，文件后缀可自定义，例如`.fingerlic`。

    Args:
        data: 授权数据。
        path: 授权文件目标路径。
    """
    encoded = encode_license(data)
    with open(path, "w", encoding="utf-8") as f:
        f.write(encoded)


def validate_current_machine(license_path: str, key: int = DEFAULT_KEY) -> bool:
    """校验授权文件是否匹配当前机器。

    Args:
        license_path: 授权文件路径。
        key: 加密初始密钥。

    Returns:
        当授权存在且绑定指纹与当前机器一致时返回True，否则返回False。
    """
    if not os.path.exists(license_path):
        return False
    try:
        with open(license_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
        data = decode_license(content, key=key)
        current_fp = compute_fingerprint()
        return data.fingerprint == current_fp
    except Exception:
        return False
