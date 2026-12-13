# 项目：本地双人国际象棋（单文件 GUI）

## 目标
在单文件 `chess_game.py` 中实现同机双人国际象棋，支持 Windows 10+/macOS/Linux 桌面，最终用 PyInstaller 打包。

## 技术栈（固定，不得更换或增加）
- Python >= 3.10
- python-chess（`import chess`）：负责全部规则。禁止自行实现走子、将军、终局判定。
- pygame-ce（`import pygame`）：负责窗口、绘制、事件。
- 只使用标准库和以上两个库。

## 运行命令
- Windows: `.venv\Scripts\python chess_game.py`
- macOS/Linux: `.venv/bin/python chess_game.py`
- 自测: 同上加 `--selftest`

## 功能清单（验收标准）
1. 棋盘 8x8，边缘标注 a–h / 1–8（随翻转变化）。窗口可缩放，棋盘始终为正方形并自适应，右侧为侧栏。
2. 三种走步方式：
   a. 点击：点己方子选中；点合法目标格走子；再点同一子取消；点另一己方子切换选中；点其它位置取消。
   b. 拖动：按下后移动超过 5px 即进入拖动，棋子中心跟随光标，原格只留半透明残影；松开在合法格则走子，否则回弹。移动不足 5px 按点击处理。
   c. 输入：底部输入框，接受 SAN（e4, Nf3, O-O, 0-0, exd8=Q）和 UCI（e2e4, e7e8q），回车提交。非法输入时输入框红框闪烁，状态栏显示原因，内容不清空。输入框获得焦点期间，单键快捷键（如 F）失效。
   选中或拖动时显示可走提示：空目标格中心画半透明暗色圆点（直径约为格宽 30%）；可吃子格画半透明圆环（贴格边）。
3. 升变：点击或拖动到底线时，在目标格处弹出 Q/R/B/N 四选一浮层；Esc 或点外部取消这步。
4. 高亮：选中格、上一步起止格（半透明黄）；被将军的王所在格画红色径向光晕。
5. 翻转：「换手自动翻转」开关（默认关）+「翻转」按钮（快捷键 F）。
6. 认输：按钮需二次确认（3 秒内再点一次，按钮文字变为「确认认输?」），确认后对局结束。
7. 终局：将死、逼和、三次重复、50 回合、子力不足、认输。用 `board.outcome(claim_draw=True)` 判定，弹出半透明结果浮层（如「将死 — 白方胜 1-0」），带「新对局」和「关闭」按钮；「关闭」仅隐藏浮层（Esc 同效），便于查看终局局面，终局后禁止走子。将杀时被将王的棋格整格标红（与将军径向光晕区分）。将军时状态栏显示「将军！」。
8. 侧栏：当前行棋方、走步记录（SAN，按回合两列，自动滚到底，支持滚轮）、双方被吃子及子力差（+N）。
9. 按钮：新对局、悔棋（撤销一步）、翻转、认输、自动翻转开关、语言切换（中/EN，侧栏右上角，无中文字体时禁用）。按钮圆角，悬停变亮，不可用时变灰。
10. 快捷键：F 翻转，Ctrl+Z 悔棋，Ctrl+N 新局，Esc 取消选中或关闭浮层。

## 视觉规范
- 常量区定义 THEME 字典：浅格 #EEEED2、深格 #769656、背景 #262421、侧栏 #302E2B、文字 #E8E6E3、强调色 #81B64C、上一步高亮 (255,255,0,90)、提示点 (0,0,0,60)。
- 所有半透明效果用 `pygame.SRCALPHA` Surface；圆形用 `pygame.gfxdraw` 抗锯齿。
- 棋子：使用 Unicode 实心字形 ♚♛♜♝♞♟（U+265A–U+265F），白黑双方都用实心字形再着色。白方填 #FFFFFF 加 2px 黑描边，黑方填 #1E1E1E 加 1px 浅灰描边。描边做法：先用描边色在 8 个方向偏移渲染，再叠加填充色。
  字体按顺序查找：segoeuisymbol, applesymbols, dejavusans, notosanssymbols2, freeserif, symbola。用 `font.metrics()` 确认字形存在；全部缺失时回退为程序绘制（圆形底 + 字母 K/Q/R/B/N/P）。
  棋子图像按尺寸缓存，窗口缩放时重建。
- UI 文案集中在 TEXT 字典，默认中文。界面字体使用 CSS 式字体链（FontChain）：按顺序尝试 microsoftyahei, pingfangsc, hiraginosansgb, stheiti, songti, arialunicode, notosanscjksc, wenquanyimicrohei, sourcehansanssc 及常见字体文件，逐字符回退——某字体缺字就用链中下一个字体渲染该字（不锁死单一字体）。字形是否存在用与 .notdef（U+FFFF 渲染）对比判定，避免豆腐块；整链都没有 CJK 时切英文 TEXT。棋子字形单独一条链（符号字体优先），全缺时程序绘制。
- 帧率上限 60；用 dirty 标志，只在有事件或动画时重绘。
- Windows 下启动时 try 调用 `ctypes.windll.shcore.SetProcessDpiAwareness(1)`。
- 输入框获得焦点时调用 `pygame.key.start_text_input()`，失焦时 stop；文本来自 TEXTINPUT 事件。

## 代码结构（单文件内按区块排列，加区块注释）
1. 常量 / THEME / TEXT
2. 字体与棋子图像资源（含回退）
3. Layout：根据窗口尺寸计算棋盘矩形、格宽、侧栏、输入框、按钮位置
4. 坐标换算：square <-> 像素，考虑 flipped
5. Game：封装 chess.Board，包含 resigned_by、result_text、auto_flip、flipped，提供 try_move(move)、parse_input(text)、undo()、new_game()、resign()、status()
6. UI 组件：Button、TextInput、MoveList、PromotionPicker、ResultOverlay
7. App：主循环 + 输入状态机 IDLE / SELECTED / DRAGGING / PROMOTING / GAME_OVER
8. selftest()
9. main()：解析 `--selftest`

## 自测（--selftest，设置 SDL_VIDEODRIVER=dummy 无窗口运行，全部 assert 通过后打印 OK）
- 愚人杀 f3 e5 g4 Qh4 → 将死，结果 0-1
- FEN "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1" → 逼和
- 输入解析："0-0"、"O-O"、"e2e4"、"Nf3"、"e7e8q"（在合适局面下）均能解析；"e9" 和非法着法返回错误信息而不抛异常
- 升变经 try_move 生效
- 64 格在翻转/不翻转下，像素 -> 格 -> 像素往返一致
- 认输后对局结束，且拒绝后续走子
- 悔棋后 board.fen() 恢复
- 在 dummy 驱动下构建 App 并渲染一帧不报错（覆盖字体回退路径）

## 工作方式（重要：控制成本）
- 一次性写出完整的 chess_game.py，不要先写骨架再分多轮填充，也不要中途征求确认。
- 写完立即运行 selftest。失败时只用编辑工具修改出错的函数，不要整文件重写。
- 不要阅读 site-packages 源码。所需 python-chess API：chess.Board, board.legal_moves, board.parse_san, chess.Move.from_uci, board.is_legal, board.is_check, board.outcome(claim_draw=True), board.san, board.push, board.pop, board.king, board.piece_at, board.turn, chess.square_file/square_rank/square。
- 不要生成 README、测试文件或其它任何文件。
- 目标代码量 900–1400 行，类型标注适度，注释简洁。
- 完成后用 5 行以内汇报：自测结果 + 需要人工检查的视觉项。
