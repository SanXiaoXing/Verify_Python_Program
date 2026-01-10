"""机器指纹采集模块。

在Windows上采集稳定的设备标识信息（如MachineGuid、MAC地址、卷序列号），
并进行标准化与哈希，生成可用于授权绑定的机器指纹字符串。

函数注释遵循Google Python风格。
"""

import hashlib
import uuid
import os
from typing import List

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
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography")
        value, _ = winreg.QueryValueEx(key, "MachineGuid")
        winreg.CloseKey(key)
        return str(value)
    except Exception:
        return ""


def _get_mac_addresses() -> List[str]:
    """获取本机有效的MAC地址列表。

    Returns:
        字符串列表，包含若干MAC地址（去除无效与随机值）。
    """
    macs: List[str] = []
    try:
        for interface in uuid._netbios_getnode() if hasattr(uuid, "_netbios_getnode") else []:
            pass  # 兼容占位（部分环境）
    except Exception:
        pass

    # 使用uuid.getnode获取一个MAC，再尝试通过网络接口枚举补充
    node = uuid.getnode()
    if (node >> 40) % 2 == 0:  # 排除随机MAC
        mac = ":".join([f"{(node >> ele) & 0xFF:02x}" for ele in range(40, -1, -8)])
        macs.append(mac)

    # 通过ipconfig/all解析补充（仅Windows）
    try:
        if os.name == "nt":
            import subprocess
            out = subprocess.check_output(["ipconfig", "/all"], encoding="gbk", errors="ignore")
            for line in out.splitlines():
                if ":" in line and ("物理地址" in line or "Physical Address" in line):
                    part = line.split(":", 1)[1].strip()
                    if part and len(part) >= 17:
                        macs.append(part[:17].lower().replace("-", ":"))
    except Exception:
        pass

    # 去重
    uniq = []
    for m in macs:
        if m and m not in uniq:
            uniq.append(m)
    return uniq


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
        res = kernel32.GetVolumeInformationW(
            ctypes.c_wchar_p("C:\\"),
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


def compute_fingerprint() -> str:
    """计算本机指纹。

    将MachineGuid、所有MAC地址、卷序列号拼接后进行SHA256哈希，再输出为十六进制字符串。

    Returns:
        指纹的十六进制字符串（长度64）。
    """
    items: List[str] = []
    items.append(_read_machine_guid())
    items.extend(_get_mac_addresses())
    items.append(_get_volume_serial())
    normalized = "|".join([i.strip().lower() for i in items if i])
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    return digest

