# 集成校验

本节说明在客户软件启动时如何进行授权校验，以及如何使用 `pyproject.toml` 控制“客户软件版本”。

## 1. 客户软件版本来自哪里

如果客户软件是通过 whl 发行并 pip 安装的：

- 版本来源：`pyproject.toml` 的 `[project].version`
- 运行时读取：`importlib.metadata.version("<你的包名>")`

## 2. 推荐的最短调用方式

导入 `verify` 并传入软件版本：

```python
from importlib.metadata import version as pkg_version
from verification_core import verify

APP_VERSION = pkg_version("verification")

if not verify("app.xinglic", APP_VERSION):
    raise RuntimeError("授权校验失败")
```

其中 `app.xinglic` 内部包含一个“证书版本”（生成证书时由管理员填写的 major/minor），校验时会对比：

`证书版本(major, minor) >= 软件版本(major, minor)`

如果你不想做版本限制（只绑定指纹），可以不传版本：

```python
from verification_core import verify

if not verify("app.xinglic"):
    raise RuntimeError("授权校验失败")
```

## 3. 授权文件路径约定

建议将证书路径做成可配置项（例如启动参数、环境变量或配置文件），避免写死在代码中。

## 4. 在项目入口阻止启动（推荐做法）

目标：当授权未通过时，项目不进入主界面/不提供服务。

### 4.1 PyQt 桌面程序（授权失败不显示主窗口）

```python
import os
import sys
from importlib.metadata import version as pkg_version

from verification_core import verify


def _license_path() -> str:
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "app.xinglic")


def require_license_or_exit() -> None:
    app_version = pkg_version("verification")
    if verify(_license_path(), app_version):
        return

    from PyQt5.QtWidgets import QApplication, QMessageBox

    QMessageBox.critical(None, "授权失败", "未通过授权校验，程序将退出。")
    QApplication.quit()
    sys.exit(1)
```

在你的入口文件中，先执行校验，再创建窗口：

```python
import sys
from PyQt5.QtWidgets import QApplication

from require_license import require_license_or_exit

if __name__ == "__main__":
    require_license_or_exit()
    app = QApplication(sys.argv)
    # window = MainWindow()
    # window.show()
    sys.exit(app.exec_())
```

### 4.2 命令行/脚本程序（授权失败直接退出）

```python
import sys
from importlib.metadata import version as pkg_version
from verification_core import verify

if not verify("app.xinglic", pkg_version("verification")):
    raise SystemExit("授权验证失败，程序退出。")
```

### 4.3 Web 服务（授权失败不启动服务）

在启动服务前执行校验即可：

```python
from importlib.metadata import version as pkg_version
from verification_core import verify

if not verify("app.xinglic", pkg_version("verification")):
    raise SystemExit("授权验证失败，服务不启动。")
```
