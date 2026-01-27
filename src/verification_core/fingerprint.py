"""机器指纹采集模块。

在Windows上采集稳定的设备标识信息（如MachineGuid、MAC地址、卷序列号），
并进行标准化与哈希，生成可用于授权绑定的机器指纹字符串。

函数注释遵循Google Python风格。
"""

import hashlib
import os
import platform
import re
import subprocess
from typing import Dict, Optional

try:
    import winreg  # Windows注册表
except ImportError:
    winreg = None


def _read_machine_guid() -> str:
    """读取Windows的MachineGuid。

    Returns:
        读取到的MachineGuid字符串；若不可用返回空字符串。
    """
    if winreg is None:
        return ""
    try:
        access = winreg.KEY_READ
        if hasattr(winreg, "KEY_WOW64_64KEY"):
            access |= winreg.KEY_WOW64_64KEY
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Cryptography",
            0,
            access,
        )
        value, _ = winreg.QueryValueEx(key, "MachineGuid")
        winreg.CloseKey(key)
        return str(value)
    except Exception:
        return ""


def _get_volume_serial() -> str:
    """获取系统盘卷序列号（Windows）。

    Returns:
        卷序列号字符串；获取失败返回空字符串。
    """
    if os.name != "nt":
        return ""
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        vol_name_buf = ctypes.create_unicode_buffer(1024)
        fs_name_buf = ctypes.create_unicode_buffer(1024)
        serial = ctypes.c_uint()
        max_comp_len = ctypes.c_uint()
        flags = ctypes.c_uint()
        system_drive = os.environ.get("SystemDrive", "C:") + "\\"
        res = kernel32.GetVolumeInformationW(
            ctypes.c_wchar_p(system_drive),
            vol_name_buf,
            1024,
            ctypes.byref(serial),
            ctypes.byref(max_comp_len),
            ctypes.byref(flags),
            fs_name_buf,
            1024,
        )
        if res:
            return f"{serial.value:08x}"
        return ""
    except Exception:
        return ""


def _run_powershell(command: str) -> str:
    """执行PowerShell命令并返回标准输出。

    Args:
        command: PowerShell命令字符串。

    Returns:
        命令输出（去除首尾空白），失败返回空字符串。
    """
    if os.name != "nt":
        return ""
    try:
        import subprocess

        out = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                command,
            ],
            encoding="utf-8",
            errors="ignore",
        )
        return (out or "").strip()
    except Exception:
        return ""


def _run_command(command: list) -> str:
    try:
        out = subprocess.check_output(
            command,
            encoding="utf-8",
            errors="ignore",
        )
        return (out or "").strip()
    except Exception:
        return ""


def _get_bios_uuid() -> str:
    """获取BIOS/系统产品UUID（Windows）。

    Returns:
        UUID字符串，失败返回空字符串。
    """
    # Win32_ComputerSystemProduct.UUID 一般在重启/换网场景稳定
    uuid_str = _run_powershell("(Get-CimInstance Win32_ComputerSystemProduct).UUID")
    return uuid_str


def _get_macos_platform_uuid() -> str:
    """获取macOS的IOPlatformUUID。"""
    if platform.system() != "Darwin":
        return ""
    out = _run_command(["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"])
    if not out:
        return ""
    match = re.search(r'"IOPlatformUUID"\s*=\s*"([^"]+)"', out)
    return match.group(1) if match else ""


def get_fingerprint_factors() -> Dict[str, str]:
    """获取指纹因子（v2，强调持久性，规避易变特征）。

    v2策略：
    - 仅使用“跨重启、跨网络变化”通常不变的因子
    - 避免MAC、IP、输入法、软件列表等易变因素

    Returns:
        因子字典，键为因子名，值为字符串。
    """
    factors: Dict[str, str] = {}
    machine_guid = _read_machine_guid()
    if machine_guid:
        factors["machine_guid"] = machine_guid

    bios_uuid = _get_bios_uuid()
    if bios_uuid and bios_uuid.lower() != "ffffffff-ffff-ffff-ffff-ffffffffffff":
        factors["bios_uuid"] = bios_uuid

    mac_platform_uuid = _get_macos_platform_uuid()
    if mac_platform_uuid:
        factors["platform_uuid"] = mac_platform_uuid

    return factors


def get_fingerprint_factors_legacy() -> Dict[str, str]:
    """获取历史指纹因子（包含卷序列号）。

    Returns:
        因子字典，键为因子名，值为字符串。
    """
    factors = dict(get_fingerprint_factors())
    volume_serial = _get_volume_serial()
    if volume_serial:
        factors["volume_serial_c"] = volume_serial
    return factors


def compute_fingerprint_legacy() -> str:
    """计算历史指纹（包含卷序列号）。"""
    return compute_fingerprint_from_factors(get_fingerprint_factors_legacy())


def compute_fingerprint_from_factors(factors: Dict[str, str]) -> str:
    """根据指纹因子计算指纹哈希。

    Args:
        factors: 指纹因子字典。

    Returns:
        指纹的十六进制字符串（长度64）。
    """
    items = []
    for k in sorted(factors.keys()):
        v = (factors.get(k) or "").strip().lower()
        if v:
            items.append(f"{k}={v}")
    normalized = "|".join(items)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def compute_fingerprint() -> str:
    """计算本机指纹（v2，稳定多因子）。"""
    return compute_fingerprint_from_factors(get_fingerprint_factors())
