# 关于python打包后的机器指纹验证并使用对应的license

- 项目已实现：
  - 机器指纹采集（`MachineGuid`、`MAC`、卷序列号）并生成指纹
  - 授权明文格式参考`tests/keygen.py`，使用相同加密与变体Base64编码
  - 自定义后缀的独立授权文件（默认：`app.xinglic`）
  - 运行时在启动处校验授权是否与本机指纹一致

## 使用步骤

- 生成授权文件：
  - `python src/tools/license_keygen.py --user 张三 --version 1.0 --output src/app.xinglic`
  - 在目标机器上运行生成工具将自动绑定该机器的指纹

- 运行程序（脚本）：
  - `python src/main.py`
  - 程序会在同目录读取`app.xinglic`并校验

- 打包为exe（示例）：
  - `pip install pyinstaller`
  - `pyinstaller -F src/main.py`
  - 将生成的`app.xinglic`与exe放置在同一目录，启动时自动校验

## 参考

- [keygen.py](file:///c:/Users/SanXiaoXing/Desktop/Code/verification/tests/keygen.py)

## 说明

- 加密初始密钥与参考脚本一致：`0x787`
- 授权明文结构顺序为：`Type#User|MajorMinor#Fingerprint#Seats#Major3Minor6Minor#0#NoGames#NoPlugins#`
- 若需自定义后缀，只需在生成时更改`--output`参数的文件名即可

