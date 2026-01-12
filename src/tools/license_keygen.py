"""授权生成命令行工具。

用参考加密方案生成绑定机器指纹的授权文件，后缀默认为`.fingerlic`。

用法示例：
    python license_keygen.py --user 张三 --version 1.0 --output app.fingerlic

函数注释遵循Google Python风格。
"""

import argparse
import os
from typing import Tuple

from src.verification_core.license import LicenseData, write_license_file
from src.verification_core.fingerprint import compute_fingerprint


def parse_version(s: str) -> Tuple[int, int]:
    """解析版本字符串为主次版本号。

    Args:
        s: 版本字符串，如"1.0"。

    Returns:
        (major, minor)元组。
    """
    parts = s.split(".")
    major = int(parts[0]) if parts else 0
    minor = int(parts[1]) if len(parts) > 1 else 0
    return major, minor


def main() -> None:
    """入口函数，解析参数并生成授权文件。"""
    parser = argparse.ArgumentParser(description="生成绑定机器指纹的授权文件")
    parser.add_argument("--user", required=True, help="授权用户名")
    parser.add_argument("--version", required=True, help="版本号，例如1.0")
    parser.add_argument(
        "--type", type=int, default=1, help="授权类型：1-专业，3-教育，4-个人"
    )
    parser.add_argument(
        "--seats", type=int, default=1, help="授权数量，默认1"
    )
    parser.add_argument(
        "--output", default="app.xinglic", help="输出授权文件路径"
    )
    args = parser.parse_args()

    major, minor = parse_version(args.version)
    fp = compute_fingerprint()
    data = LicenseData(
        license_type=args.type,
        user_name=args.user,
        major=major,
        minor=minor,
        fingerprint=fp,
        seats=args.seats,
    )

    out_path = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    write_license_file(data, out_path)
    print(f"[*] Success! license file: {out_path}")


if __name__ == "__main__":
    main()

