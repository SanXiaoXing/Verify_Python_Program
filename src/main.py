import os
import sys

# 临时调整 path 以便导入本地 SDK (在实际项目中应通过 pip 安装)
if getattr(sys, "frozen", False):
    # 打包后的环境，使用 sys.executable 的目录
    base_dir = os.path.dirname(sys.executable)
else:
    # 开发环境，使用 __file__ 的目录
    base_dir = os.path.dirname(os.path.abspath(__file__))

# 添加模块路径
sys.path.insert(0, os.path.join(base_dir, "verification_core"))
from verification_core.license import validate_current_machine


def print_hi(name):
    """示例业务函数。

    Args:
        name: 名称字符串。

    Returns:
        无返回值，打印问候语。
    """
    print(f"Hi, {name}")


def _license_path() -> str:
    """获取授权文件路径。

    优先使用当前脚本所在目录的`app.xinglic`，打包为exe时同样生效。

    Returns:
        授权文件的绝对路径。
    """
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "app.xinglic")


def _pause_exit(code: int):
    """暂停并退出，防止窗口闪退。"""
    print("\n按回车键退出程序...")
    try:
        input()
    except Exception:
        pass
    sys.exit(code)


if __name__ == "__main__":
    lic_path = _license_path()
    
    # 增加更详细的调试信息（可选）
    print(f"[*] 正在检查授权文件: {lic_path}")
    
    if not os.path.exists(lic_path):
        print(f"[!] 错误: 未找到授权文件")
        print(f"    请将 app.xinglic 放置在: {os.path.dirname(lic_path)}")
        _pause_exit(1)

    if not validate_current_machine(lic_path):
        print("[!] 错误: 许可校验失败")
        print("    可能原因: 授权已过期、文件损坏或与当前机器指纹不匹配。")
        print("    请联系管理员重新生成证书。")
        _pause_exit(1)

    print("[*] 授权校验通过！")
    print_hi("PyCharm")
    
    # 如果是 CLI 工具，这里可以继续执行业务逻辑
    # 如果是 GUI 程序，这里启动主窗口
    _pause_exit(0)
