# 安装与运行

## 环境要求

- Python >= 3.8

## 作为库使用（推荐）

当你已经将客户软件打包成 whl 并通过 pip 安装后，运行时应通过包元数据读取软件版本，再进行授权校验。

示例：

```python
from importlib.metadata import version as pkg_version
from verification_core import verify

APP_VERSION = pkg_version("verification")  # 这里填客户软件自己的包名（pyproject.toml 的 [project].name）

if not verify("app.xinglic", APP_VERSION):
    raise RuntimeError("授权校验失败：版本不匹配或指纹不匹配")
```

## 本地预览文档

安装 MkDocs：

```bash
pip install mkdocs
```

启动本地预览：

```bash
mkdocs serve
```

构建静态站点：

```bash
mkdocs build
```
