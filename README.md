# 机器指纹验证与授权系统 (Verification System)

本项目提供了一套完整的软件授权验证方案，包含核心 SDK、指纹采集工具和证书生成工具。

## 1. 软件架构

项目已重构为三个独立部分：

1.  **Verification Core SDK (`src/verification_core`)**:
    *   核心算法库，包含指纹计算（不依赖网络，稳定可靠）、加密解密、License 生成与校验。
    *   可打包为 `whl` 供其他 Python 项目离线安装。

2.  **指纹采集器 (`src/collector`)**:
    *   最终用户在目标机器上运行。
    *   提供图形界面，一键生成 `machine_info.json` 文件。
    *   **解决问题**：包含错误提示与暂停逻辑，防止程序闪退。

3.  **证书生成器 (`src/generator`)**:
    *   管理员使用。
    *   提供图形界面，导入用户的 JSON 文件，生成 `app.xinglic` 授权证书。

## 2. 使用流程

### 第一步：打包软件 (管理员)

1.  **打包指纹采集器**：
    ```bash
    pyinstaller -F -w src/collector/main.py -n FingerprintCollector
    ```
    将生成的 `FingerprintCollector.exe` 发送给用户。

2.  **打包证书生成器** (自用)：
    ```bash
    pyinstaller -F -w src/generator/main.py -n LicenseGenerator
    ```

### 第二步：采集指纹 (用户)

1.  用户在目标电脑运行 `FingerprintCollector.exe`。
2.  点击“导出指纹文件”，保存为 `hostname_fingerprint.json`。
3.  将该 JSON 文件发送给管理员。

### 第三步：生成证书 (管理员)

1.  管理员运行 `LicenseGenerator.exe`。
2.  点击“导入指纹文件”，选择用户发来的 JSON。
3.  填写授权信息（用户、版本、期限等）。
4.  点击生成，获得 `app.xinglic` 文件。
5.  将 `app.xinglic` 发回给用户。

### 第四步：集成验证 (开发人员)

在您的应用项目中集成 SDK：

1.  **生成 SDK 包**：
    ```bash
    cd src/verification_core
    python setup.py bdist_wheel
    ```
    得到 `dist/verification_core-1.0.0-py3-none-any.whl`。

2.  **安装 SDK**：
    ```bash
    pip install verification_core-1.0.0-py3-none-any.whl
    ```

3.  **代码调用**：
    ```python
    from verification_core.license import validate_current_machine
    
    # 校验同目录下的证书
    if not validate_current_machine("app.xinglic"):
        print("授权验证失败！")
        input("按回车退出...")
        sys.exit(1)
    ```

## 3. 常见问题解决

*   **Q: 为什么旧版 exe 打不开？**
    *   A: 旧版程序校验失败后可能直接退出，导致窗口一闪而过。新版 SDK 和示例代码增加了 `input()` 暂停逻辑，确保用户能看到“授权验证失败”的具体提示。
*   **Q: 更换网络后授权失效？**
    *   A: 新版指纹算法已移除 MAC 地址依赖，仅使用 `MachineGuid` (注册表) 和 `VolumeSerial` (C盘序列号)，确保断网、换网环境下指纹稳定不变。

## 4. 参考

*   [Crypto Core](file:///src/verification_core/crypto.py)
*   [Fingerprint Algo](file:///src/verification_core/fingerprint.py)
