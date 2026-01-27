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

### 打包注意（采集器/生成器找不到 src 的原因）

PyInstaller 打包后运行环境里不会保留你的源码目录结构（通常没有 `src/`），因此：
- 不要依赖 `from src.xxx import ...`
- 使用“可执行文件所在目录 + 相对路径”的方式加载本地模块，或把 SDK 作为 package 打进 exe

本项目的采集器已在代码里做了兼容处理：[collector/main.py](file:///c:/Users/SanXiaoXing/Desktop/Code/verification/src/collector/main.py) 会在 frozen 环境下把 `sys.executable` 所在目录加入 `sys.path`，从而正确导入 `verification_core`。

推荐打包命令（Windows）：
```bash
C:\Soft\Anaconda\envs\pro3810\python.exe -m pip install pyinstaller

# onefile + windowed
C:\Soft\Anaconda\envs\pro3810\python.exe -m PyInstaller -F -w src\collector\main.py -n FingerprintCollector `
  --add-data "src\verification_core;verification_core" `
  --add-data "assets;assets" `
  --hidden-import PyQt5.QtSvg
```

说明：
- `--add-data "源路径;目标路径"`：Windows 下使用分号 `;`
- 目标路径设置为 `verification_core`，这样 exe 旁边就会有同名目录供导入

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
    python -m pip install -U pip build
    python -m build --wheel
    ```
    得到 `dist/verification-0.2.0-py3-none-any.whl`（版本号以 `pyproject.toml` 为准）。

2.  **安装 SDK**：
    ```bash
    pip install dist/verification-0.2.0-py3-none-any.whl
    ```

3.  **代码调用**：
    ```python
    import sys
    from importlib.metadata import version as pkg_version

    from verification_core import verify
    
    # 从安装包元数据读取“客户软件版本”（来源于客户软件 pyproject.toml 的 [project].version）
    app_version = pkg_version("verification")

    # 校验同目录下的证书（包含指纹校验 + 版本校验）
    if not verify("app.xinglic", app_version):
        print("授权验证失败！")
        input("按回车退出...")
        sys.exit(1)
    ```

## 5. 文档（MkDocs）

本项目使用 MkDocs 维护文档，入口位于 `docs/`，配置文件为 `mkdocs.yml`。

```bash
pip install -e ".[docs]"
mkdocs serve
```

## 6. 发布 whl 到 GitHub Release

### 方式 A：自动发布（推荐）

项目已内置 GitHub Actions 工作流：当你推送形如 `v0.1.1` 的 tag 时，会自动构建 `dist/*.whl` 与 `dist/*.tar.gz`，并创建对应的 GitHub Release 后上传为附件。

1. 修改版本号：更新 `pyproject.toml` 的 `[project].version`
2. 打 tag（tag 名建议与版本一致，前缀 `v`）：
    ```bash
    git tag v0.2.0
    git push origin v0.2.0
    ```
3. 在 GitHub 仓库的 Releases 页面查看生成的 Release 与附件

工作流配置文件：

- `.github/workflows/release.yml`

### 方式 B：手动上传

1. 本地构建：
    ```bash
    python -m pip install -U pip build
    python -m build
    ```
2. 打开 GitHub → Releases → Draft a new release
3. Upload artifacts：上传 `dist/` 目录下的 `.whl` 和 `.tar.gz`
4. Publish release

## 3. 常见问题解决

*   **Q: 为什么旧版 exe 打不开？**
    *   A: 旧版程序校验失败后可能直接退出，导致窗口一闪而过。新版 SDK 和示例代码增加了 `input()` 暂停逻辑，确保用户能看到“授权验证失败”的具体提示。
*   **Q: 更换网络后授权失效？**
    *   A: 新版指纹算法已移除 MAC 地址依赖，使用更稳定的因子组合（`MachineGuid`、BIOS UUID），确保断网、换网场景下指纹通常不变。
*   **Q: 为什么重启后设备指纹会变化？**
    *   A: 这是“易变特征”导致的（如MAC/网卡枚举顺序、网络配置、软件/输入法等）。本项目将指纹因子分为“稳定因子”和“易变因子”，v2只选用稳定因子并在采集JSON中记录因子，保证可复现。
*   **Q: 指纹易变性如何处理，才能保证持久性？**
    *   A: 关键策略是“多因子 + 去易变 + 可复现”。采集端导出 `factors`，生成端可基于 `factors` 重算指纹，避免因环境差异导致不一致。

## 4. 参考

*   [Crypto Core](file:///src/verification_core/crypto.py)
*   [Fingerprint Algo](file:///src/verification_core/fingerprint.py)
