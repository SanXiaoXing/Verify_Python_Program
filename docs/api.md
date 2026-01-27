# API 参考

## verification_core.verify

`verify(license_path, software_version=None, key=DEFAULT_KEY) -> bool`

用途：

- 校验授权文件是否存在
- 校验授权文件中的机器指纹是否与当前机器一致
- 当提供 `software_version` 时，额外校验证书版本是否满足要求

参数：

- `license_path`：授权文件路径（例如 `app.xinglic`）
- `software_version`：客户软件版本，可传字符串 `"1.2"` 或 `(1, 2)`
- `key`：加密初始密钥（一般不需要修改）

返回：

- `True`：校验通过
- `False`：校验失败（文件不存在、解密失败、指纹不匹配、版本不满足等）

示例：

```python
from importlib.metadata import version as pkg_version
from verification_core import verify

ok = verify("app.xinglic", pkg_version("verification"))
```

## verification_core.validate_current_machine_with_version

`validate_current_machine_with_version(license_path, software_version, key=DEFAULT_KEY) -> bool`

与 `verify` 等价，保留该函数名用于兼容旧调用代码。
