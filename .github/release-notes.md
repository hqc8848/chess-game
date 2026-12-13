本地双人国际象棋（单文件 GUI，python-chess + pygame-ce）。

## 下载

| 平台 | 文件 | 说明 |
| --- | --- | --- |
| Windows 64 位 | `chess-game-windows-x64.zip` | 解压后双击 `chess-game.exe` |
| Windows 32 位 | `chess-game-windows-x86.zip` | 解压后双击 `chess-game.exe` |
| Linux 64 位 (x86_64) | `chess-game-linux-x64.tar.gz` | `tar xzf ... && ./chess-game` |
| Linux arm64 (aarch64) | `chess-game-linux-arm64.tar.gz` | `tar xzf ... && ./chess-game` |
| macOS arm64 (Apple Silicon) | `chess-game-macos-arm64.zip` | 解压后打开 `chess-game.app` |

## 说明

- 首次运行如遇系统安全提示：Windows 选择「更多信息 → 仍要运行」；macOS 因未签名，需执行
  `xattr -dr com.apple.quarantine chess-game.app`（或在「隐私与安全性」中允许）。
- 命令行自测：`chess-game --selftest`。
- 快捷键：`F` 翻转、`Ctrl+Z` 悔棋、`Ctrl+N` 新对局、`Esc` 取消/关闭浮层。
- 本页文件由 GitHub Actions 在各平台原生构建并自测通过后自动发布。
