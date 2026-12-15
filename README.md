# 本地双人国际象棋

单文件 Python 桌面 GUI，规则由 `python-chess` 负责，窗口与绘制使用 `pygame-ce`。
支持 Windows、Linux 和 macOS，适合同机双人对弈。

## 下载

前往 [Releases](https://github.com/hqc8848/chess-game/releases/latest) 下载对应平台的单文件程序。
文件名中的 `<VERSION>` 与 tag 一致（例如 `v1.0.0`）。

| 平台 | 资产 |
| --- | --- |
| Windows x86_64 | `chess-game-<VERSION>-windows-x86_64.exe` |
| Linux x86_64 | `chess-game-<VERSION>-linux-x86_64` |
| Linux arm64 (aarch64) | `chess-game-<VERSION>-linux-aarch64` |
| macOS arm64 (Apple Silicon) | `chess-game-<VERSION>-macos-arm64` |
| SHA-256 校验和 | `SHA256SUMS.txt` |

校验下载文件（与上述资产放在同一目录）：

```bash
# Linux
sha256sum -c SHA256SUMS.txt

# macOS
shasum -a 256 -c SHA256SUMS.txt
```

Linux 和 macOS 首次运行需加执行权限：

```bash
chmod +x chess-game-<VERSION>-linux-x86_64
./chess-game-<VERSION>-linux-x86_64
```

macOS 未签名/未公证时，可能需在「系统设置 → 隐私与安全性」允许，或移除隔离属性：

```bash
xattr -dr com.apple.quarantine chess-game-<VERSION>-macos-arm64
```

Windows 若出现 SmartScreen 提示，可选择「更多信息 → 仍要运行」。命令行自测：
`chess-game-<VERSION>-<platform> --selftest`。

## 从源码运行

需要 Python 3.10+。

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python chess_game.py
```

无窗口自测：

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python chess_game.py --selftest
```

## 本地构建

在目标平台上使用对应架构的 Python（不要交叉编译）：

```bash
python -m pip install -r requirements.txt pyinstaller
python chess_game.py --selftest
python -m PyInstaller --noconfirm --onefile --clean --name chess-game chess_game.py
```

产物为 `dist/chess-game`（Windows 为 `dist/chess-game.exe`）。项目没有额外的资源文件，
不依赖 `--add-data`。

## 发布流程

`.github/workflows/release.yml` 在推送 `v*` tag 或手动触发时运行，矩阵固定为 4 个原生目标：

| 资产 | Runner | 断言架构 |
| --- | --- | --- |
| `windows-x86_64.exe` | `windows-latest` | AMD64 |
| `linux-x86_64` | `ubuntu-24.04` | x86_64 |
| `linux-aarch64` | `ubuntu-24.04-arm` | aarch64 |
| `macos-arm64` | `macos-15` | arm64 |

每个 job 会断言 runner 与 setup-python 的架构、运行源码自测、用 PyInstaller
`--onefile --clean` 打包、自测打包产物、检查可执行文件头中的真实架构并生成该资产的 SHA-256。
Release job 汇总 4 份校验和为 `SHA256SUMS.txt`，校验全部资产后附加到对应 tag 的 Release。

发布新版本：

```bash
git tag v1.0.0
git push origin v1.0.0
gh run list --workflow=release.yml --limit=5
gh release view v1.0.0
```

手动触发只构建并上传 Actions artifacts，不创建 Release（除非触发 ref 本身是 `v*` tag）。
发布说明由 workflow 自动写入版本、平台与构建方式。
