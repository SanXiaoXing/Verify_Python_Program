# 常见问题

## 1. 为什么不直接读取 pyproject.toml 当作运行时版本

当客户软件以 whl 形式分发并 pip 安装后，运行环境通常只有安装后的包与元数据，不会包含项目源码与 `pyproject.toml` 文件。

因此运行时推荐用 `importlib.metadata.version("<包名>")` 读取版本，这个版本来自你打包时的 `pyproject.toml`。

## 2. 版本校验规则是什么

当你在校验时传入 `software_version` 时，会要求：

`证书版本(major, minor) >= 软件版本(major, minor)`

证书版本是在生成证书时填写的 `major/minor`（例如 GUI 生成器 `src/generator/main.py` 的“软件版本”输入框）。

如果不传 `software_version`，则只做指纹校验，不做版本限制。

## 3. 授权文件放哪里

建议让授权文件路径可配置（启动参数/环境变量/配置文件），默认可以放在工作目录并命名为 `app.xinglic`。
