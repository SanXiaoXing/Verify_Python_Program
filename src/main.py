import os
from verification.license import validate_current_machine


def print_hi(name):
    """示例业务函数。

    Args:
        name: 名称字符串。

    Returns:
        无返回值，打印问候语。
    """
    print(f"Hi, {name}")


# 按装订区域中的绿色按钮以运行脚本。
def _license_path() -> str:
    """获取授权文件路径。

    优先使用当前脚本所在目录的`app.fingerlic`，打包为exe时同样生效。

    Returns:
        授权文件的绝对路径。
    """
    import sys
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "app.xinglic")


if __name__ == "__main__":
    lic_path = _license_path()
    if not validate_current_machine(lic_path):
        print("[!] 许可校验失败：授权不存在或不匹配当前机器指纹")
        print(f"[!] 请在同目录放置授权文件：{lic_path}")
        raise SystemExit(1)
    print_hi("PyCharm")

# 访问 https://www.jetbrains.com/help/pycharm/ 获取 PyCharm 帮助
