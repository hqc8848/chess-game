#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地双人国际象棋（单文件 GUI）。

技术栈：python-chess（规则）+ pygame-ce（窗口/绘制/事件）。
运行：.venv/bin/python chess_game.py [--selftest]
"""

from __future__ import annotations

import ctypes
import math
import os
import re
import sys

import chess
import pygame
import pygame.gfxdraw


# ---------------------------------------------------------------------------
# 1. 常量 / THEME / TEXT
# ---------------------------------------------------------------------------

THEME = {
    "light": (238, 238, 210),       # #EEEED2 浅格
    "dark": (118, 150, 86),         # #769656 深格
    "bg": (38, 36, 33),             # #262421 背景
    "sidebar": (48, 46, 43),        # #302E2B 侧栏
    "text": (232, 230, 227),        # #E8E6E3 文字
    "accent": (129, 182, 76),       # #81B64C 强调色
    "last_move": (255, 255, 0, 90),  # 上一步起止格高亮
    "selected": (255, 255, 0, 60),   # 选中格高亮
    "hint_dot": (0, 0, 0, 60),       # 可走空目标格提示点
    "hint_ring": (200, 60, 60, 90),  # 可吃子格提示环
    "check_glow": (255, 0, 0, 180),  # 将军光晕
}

TEXT_ZH = {
    "window_title": "国际象棋",
    "white": "白方",
    "black": "黑方",
    "turn_white": "白方走棋",
    "turn_black": "黑方走棋",
    "check": "将军！",
    "new_game": "新对局",
    "close": "关闭",
    "undo": "悔棋",
    "flip": "翻转",
    "resign": "认输",
    "confirm_resign": "确认认输?",
    "auto_flip": "换手自动翻转",
    "input_placeholder": "输入着法 e4 或 e2e4",
    "material": "子力差",
    "result_checkmate": "将死",
    "result_stalemate": "逼和",
    "result_insufficient": "子力不足",
    "result_75": "75回合规则",
    "result_50": "50回合规则",
    "result_threefold": "三次重复",
    "result_fivefold": "五重重复",
    "resign_by": "认输",
    "fmt_win": "{term} — {side}胜 {score}",
    "fmt_draw": "{term} — {score}",
    "fmt_resign": "{loser}认输 — {winner}胜 {score}",
    "wins": "胜",
    "draw": "平局",
    "white_win_score": "1-0",
    "black_win_score": "0-1",
    "draw_score": "½-½",
    "invalid_move": "非法着法",
    "invalid_input": "无法解析着法",
    "game_over": "对局已结束",
    "no_moves_to_undo": "没有可悔的棋",
    "promotion": "选择升变棋子",
}

TEXT_EN = {
    "window_title": "Chess",
    "white": "White",
    "black": "Black",
    "turn_white": "White to move",
    "turn_black": "Black to move",
    "check": "Check!",
    "new_game": "New Game",
    "close": "Close",
    "undo": "Undo",
    "flip": "Flip",
    "resign": "Resign",
    "confirm_resign": "Confirm Resign?",
    "auto_flip": "Auto-flip on move",
    "input_placeholder": "Move: e4 or e2e4",
    "material": "Material",
    "result_checkmate": "Checkmate",
    "result_stalemate": "Stalemate",
    "result_insufficient": "Insufficient material",
    "result_75": "75-move rule",
    "result_50": "50-move rule",
    "result_threefold": "Threefold repetition",
    "result_fivefold": "Fivefold repetition",
    "resign_by": "resigned",
    "fmt_win": "{term} — {side} wins {score}",
    "fmt_draw": "{term} — {score}",
    "fmt_resign": "{loser} resigned — {winner} wins {score}",
    "wins": "wins",
    "draw": "Draw",
    "white_win_score": "1-0",
    "black_win_score": "0-1",
    "draw_score": "½-½",
    "invalid_move": "Illegal move",
    "invalid_input": "Could not parse move",
    "game_over": "Game is over",
    "no_moves_to_undo": "No move to undo",
    "promotion": "Choose promotion piece",
}

TEXT = dict(TEXT_ZH)

# 棋子字形：全部使用实心字形再着色。
PIECE_CHARS = {1: "\u265F", 2: "\u265E", 3: "\u265D", 4: "\u265C", 5: "\u265B", 6: "\u265A"}
PIECE_LETTERS = {1: "P", 2: "N", 3: "B", 4: "R", 5: "Q", 6: "K"}

PIECE_FONT_NAMES = [
    "segoeuisymbol", "segoe ui symbol",
    "applesymbols", "apple symbols",
    "dejavusans", "dejavu sans",
    "notosanssymbols2", "noto sans symbols 2",
    "freeserif", "free serif",
    "symbola",
]

UI_FONT_NAMES = [
    "microsoftyahei", "microsoft yahei", "msyh",
    "pingfangsc", "pingfang sc", "pingfang",
    "hiraginosansgb", "hiragino sans gb",
    "stheitimedium", "stheiti light", "songti", "arialunicode",
    "notosanscjksc", "noto sans cjk sc", "notosanscjk",
    "sourcehansanssc", "source han sans sc",
    "wenquanyimicrohei", "wenquanyi micro hei",
    "wenquanyizenhei", "wqymicrohei", "wqyzenhei",
    "droidsansfallback", "simhei",
]

# 常见中文字体文件兜底路径（match_font 找不到名字时直接试文件）
UI_FONT_FILES = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/msyh.ttf",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/simsun.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
]


# ---------------------------------------------------------------------------
# 2. 字体与棋子图像资源（含回退）
# ---------------------------------------------------------------------------

PROBE_SIZE = 32


def build_font_paths() -> list[str]:
    """按优先级收集可用字体路径，构成 CSS 式字体链。"""
    paths: list[str] = []
    for name in UI_FONT_NAMES:
        paths.append(pygame.font.match_font(name))
    paths.extend(UI_FONT_FILES)
    for name in PIECE_FONT_NAMES:
        paths.append(pygame.font.match_font(name))
    for name in ("arial", "helvetica", "segoeui", "notosans", "liberationsans", "dejavusans"):
        paths.append(pygame.font.match_font(name))
    paths.append(pygame.font.get_default_font())
    return [p for p in paths if p]


def build_piece_paths() -> list[str]:
    """棋子字形优先用符号字体，再退到中文/西文字体。"""
    paths: list[str] = []
    for name in PIECE_FONT_NAMES:
        paths.append(pygame.font.match_font(name))
    paths.extend(UI_FONT_FILES)
    for name in UI_FONT_NAMES:
        paths.append(pygame.font.match_font(name))
    paths.append(pygame.font.get_default_font())
    return [p for p in paths if p]


class FontChain:
    """CSS 风格字体链：缺字时自动用下一个字体渲染该字符。"""

    def __init__(self, paths):
        self.paths: list[str] = []
        seen = set()
        for p in paths:
            if p and p not in seen:
                seen.add(p)
                self.paths.append(p)
        self._loaded: dict[int, list[tuple[str, pygame.font.Font]]] = {}
        self._probe: dict[str, pygame.font.Font | None] = {}
        self._notdef: dict[str, tuple | None] = {}
        self._cover: dict[tuple[str, str], bool] = {}

    def _fonts(self, size: int):
        pairs = self._loaded.get(size)
        if pairs is None:
            pairs = []
            for path in self.paths:
                try:
                    pairs.append((path, pygame.font.Font(path, size)))
                except Exception:
                    continue
            if not pairs:
                pairs = [("", pygame.font.Font(None, size))]
            self._loaded[size] = pairs
        return pairs

    def _probe_font(self, path: str):
        if path in self._probe:
            return self._probe[path]
        try:
            font = pygame.font.Font(path, PROBE_SIZE) if path else pygame.font.Font(None, PROBE_SIZE)
        except Exception:
            font = None
        self._probe[path] = font
        return font

    @staticmethod
    def _sig(font, ch: str):
        try:
            s = font.render(ch, True, (255, 255, 255))
            return (s.get_width(), s.get_height(), pygame.image.tobytes(s, "RGBA"))
        except Exception:
            return None

    def _covers(self, path: str, ch: str) -> bool:
        """字形存在 => 与 .notdef（用 U+FFFF 取样）渲染结果不同。"""
        if ch in (" ", "\t", "\n"):
            return True
        key = (path, ch)
        if key in self._cover:
            return self._cover[key]
        font = self._probe_font(path)
        if font is None:
            ok = False
        else:
            if path not in self._notdef:
                self._notdef[path] = self._sig(font, "\uFFFF")
            sig = self._sig(font, ch)
            ok = sig is not None and sig != self._notdef[path]
        self._cover[key] = ok
        return ok

    def covers(self, ch: str, size: int = 20) -> bool:
        for path, _font in self._fonts(size):
            if self._covers(path, ch):
                return True
        return False

    def font_for(self, ch: str, size: int):
        for path, font in self._fonts(size):
            if self._covers(path, ch):
                return font
        return None

    def any_font(self, size: int):
        return self._fonts(size)[0][1]


class UiFont:
    """把字体链包装成类似 pygame.font.Font 的对象（render / get_height ...）。"""

    def __init__(self, chain: FontChain, size: int):
        self.chain = chain
        self.px = int(size)
        self._base = chain.any_font(self.px)
        self._cache: dict[tuple, pygame.Surface] = {}

    def runs(self, text: str):
        """按字体切分成连续片段。"""
        out: list[tuple[pygame.font.Font, str]] = []
        cur = None
        buf: list[str] = []
        for ch in text:
            font = self.chain.font_for(ch, self.px) or self._base
            if font is not cur:
                if cur is not None:
                    out.append((cur, "".join(buf)))
                cur = font
                buf = []
            buf.append(ch)
        if cur is not None:
            out.append((cur, "".join(buf)))
        return out

    def render(self, text: str, antialias: bool = True, color=(255, 255, 255)):
        key = (text, antialias, tuple(color))
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        parts = []
        for font, run in self.runs(text):
            parts.append((font, font.render(run, antialias, color)))
        if not parts:
            out = pygame.Surface((1, max(1, self.get_height())), pygame.SRCALPHA)
            self._cache[key] = out
            return out
        width = sum(s.get_width() for _f, s in parts)
        baseline = max(f.get_ascent() for f, _s in parts)
        tops = [baseline - f.get_ascent() for f, _s in parts]
        # 部分字体 descent 为负，用实际表面高度兜底，避免底部被裁掉
        height = max(t + s.get_height() for t, (_f, s) in zip(tops, parts))
        out = pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA)
        x = 0
        for (font, surf), top in zip(parts, tops):
            out.blit(surf, (x, top))
            x += surf.get_width()
        if len(self._cache) > 512:
            self._cache.clear()
        self._cache[key] = out
        return out

    def get_height(self) -> int:
        return self._base.get_height()

    def get_ascent(self) -> int:
        return self._base.get_ascent()

    def get_descent(self) -> int:
        return self._base.get_descent()

    def get_linesize(self) -> int:
        return self._base.get_linesize()


def set_text(lang: str):
    """原地切换界面文案（TEXT 被各模块引用，必须原地更新）。"""
    TEXT.clear()
    TEXT.update(TEXT_ZH if lang == "zh" else TEXT_EN)


def render_piece(size: int, piece_type: int, is_white: bool,
                 chain: "FontChain | None") -> pygame.Surface:
    """渲染一枚棋子图像，尺寸 size x size（字形经字体链逐字回退）。"""
    size = max(8, int(size))
    char = PIECE_CHARS[piece_type]
    inner = max(10, int(size * 0.78))
    font = chain.font_for(char, inner) if chain is not None else None
    if font is None:
        return render_piece_fallback(size, piece_type, is_white, chain)

    fill = (255, 255, 255) if is_white else (30, 30, 30)
    outline = (0, 0, 0) if is_white else (175, 175, 175)
    outline_w = 2 if is_white else 1
    fg = pygame.transform.smoothscale(font.render(char, True, fill), (inner, inner))
    og = pygame.transform.smoothscale(font.render(char, True, outline), (inner, inner))

    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pad = (size - inner) // 2
    offsets = [(-outline_w, 0), (outline_w, 0), (0, -outline_w), (0, outline_w),
               (-outline_w, -outline_w), (outline_w, -outline_w),
               (-outline_w, outline_w), (outline_w, outline_w)]
    for dx, dy in offsets:
        surf.blit(og, (pad + dx, pad + dy))
    surf.blit(fg, (pad, pad))
    return surf


def render_piece_fallback(size: int, piece_type: int, is_white: bool,
                          chain: "FontChain | None") -> pygame.Surface:
    """字形字体缺失时回退：圆形底 + 字母。"""
    size = max(8, int(size))
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size // 2
    r = max(3, int(size * 0.40))
    base = (245, 245, 245) if is_white else (58, 58, 58)
    edge = (0, 0, 0) if is_white else (185, 185, 185)

    pygame.gfxdraw.filled_circle(surf, c, c, r, edge)
    pygame.gfxdraw.filled_circle(surf, c, c, r - 2, base)
    pygame.gfxdraw.aacircle(surf, c, c, r, edge)

    letter = PIECE_LETTERS[piece_type]
    font_size = max(8, int(size * 0.62))
    font = chain.font_for(letter, font_size) if chain is not None else None
    if font is None:
        font = pygame.font.Font(None, font_size)
    color = (0, 0, 0) if is_white else (235, 235, 235)
    text = font.render(letter, True, color)
    surf.blit(text, text.get_rect(center=(c, c)))
    return surf


# ---------------------------------------------------------------------------
# 3. Layout
# ---------------------------------------------------------------------------

class Layout:
    """根据窗口尺寸计算棋盘、侧栏、输入框、按钮位置。"""

    def __init__(self, w: int, h: int):
        self.compute(w, h)

    def compute(self, w: int, h: int):
        side_w = max(240, min(320, int(w * 0.27)))
        margin = 16
        label = 22  # 坐标标注预留空间

        grid_w = w - side_w - margin * 2 - label
        grid_h = h - margin * 2 - label
        board = max(160, min(grid_w, grid_h))
        board = int(board) // 8 * 8  # 保证格宽为整数，铺满无缝隙
        board = max(64, board)

        self.board_rect = pygame.Rect(margin + label, margin, board, board)
        self.sq = board // 8
        self.sidebar = pygame.Rect(w - side_w - margin, margin, side_w, max(220, h - 2 * margin))

        x = self.sidebar.x + 12
        sw = self.sidebar.w - 24
        y = self.sidebar.y + 10

        self.turn_rect = pygame.Rect(x, y, sw, 26)
        self.lang_rect = pygame.Rect(self.turn_rect.right - 54, y, 54, 24)
        y += 30
        self.status_rect = pygame.Rect(x, y, sw, 20)
        y += 26
        self.captured_rect = pygame.Rect(x, y, sw, 64)
        y += 70

        input_h = 36
        self.input_rect = pygame.Rect(x, self.sidebar.bottom - 10 - input_h, sw, input_h)

        btn_h = 34
        gap = 8
        self.auto_btn = pygame.Rect(x, self.input_rect.y - gap - btn_h, sw, btn_h)
        row2_y = self.auto_btn.y - gap - btn_h
        row1_y = row2_y - gap - btn_h
        bw = (sw - gap) // 2

        self.btn_new = pygame.Rect(x, row1_y, bw, btn_h)
        self.btn_undo = pygame.Rect(x + bw + gap, row1_y, bw, btn_h)
        self.btn_flip = pygame.Rect(x, row2_y, bw, btn_h)
        self.btn_resign = pygame.Rect(x + bw + gap, row2_y, bw, btn_h)

        self.movelist_rect = pygame.Rect(x, y, sw, max(0, row1_y - gap - y))


# ---------------------------------------------------------------------------
# 4. 坐标换算：square <-> 像素，考虑 flipped
# ---------------------------------------------------------------------------

def square_center(sq: int, board_rect: pygame.Rect, cell: float, flipped: bool):
    """返回棋盘格中心像素坐标。"""
    f = chess.square_file(sq)
    r = chess.square_rank(sq)
    if flipped:
        col = 7 - f
        row = r
    else:
        col = f
        row = 7 - r
    x = board_rect.x + int((col + 0.5) * cell)
    y = board_rect.y + int((row + 0.5) * cell)
    return x, y


def square_at(pos, board_rect: pygame.Rect, cell: float, flipped: bool) -> int | None:
    """像素坐标 -> 格索引；不在棋盘内返回 None。"""
    x, y = pos
    if not board_rect.collidepoint(x, y):
        return None
    col = int((x - board_rect.x) // cell)
    row = int((y - board_rect.y) // cell)
    col = max(0, min(7, col))
    row = max(0, min(7, row))
    if flipped:
        f = 7 - col
        r = row
    else:
        f = col
        r = 7 - row
    return chess.square(f, r)


def square_screen_rect(sq: int, board_rect: pygame.Rect, cell: float, flipped: bool) -> pygame.Rect:
    cx, cy = square_center(sq, board_rect, cell, flipped)
    return pygame.Rect(int(cx - cell / 2), int(cy - cell / 2), int(cell), int(cell))


# ---------------------------------------------------------------------------
# 5. Game
# ---------------------------------------------------------------------------

INITIAL_COUNTS = {chess.PAWN: 8, chess.KNIGHT: 2, chess.BISHOP: 2, chess.ROOK: 2, chess.QUEEN: 1, chess.KING: 1}
PIECE_VALUES = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}


class Game:
    """封装 chess.Board，负责全部规则。"""

    def __init__(self):
        self.board = chess.Board()
        self.moves: list[chess.Move] = []
        self.sans: list[str] = []
        self.resigned_by: bool | None = None
        self.result_text: str | None = None
        self.auto_flip = False
        self.flipped = False

    def is_over(self) -> bool:
        return self.result_text is not None

    def try_move(self, move: chess.Move):
        """尝试执行走子，返回 (是否成功, 消息)。"""
        if self.is_over():
            return False, TEXT["game_over"]
        if move not in self.board.legal_moves:
            return False, TEXT["invalid_move"]

        self.sans.append(self.board.san(move))
        self.board.push(move)
        self.moves.append(move)

        if self.auto_flip:
            self.flipped = not self.flipped

        self._update_outcome()
        return True, self.result_text or ""

    def _update_outcome(self):
        out = self.board.outcome(claim_draw=True)
        self.result_text = self._format_outcome(out) if out is not None else None

    def _format_outcome(self, out) -> str:
        term = out.termination
        if term == chess.Termination.CHECKMATE:
            winner = out.winner
            name = TEXT["white"] if winner == chess.WHITE else TEXT["black"]
            score = TEXT["white_win_score"] if winner == chess.WHITE else TEXT["black_win_score"]
            return TEXT["fmt_win"].format(term=TEXT["result_checkmate"], side=name, score=score)
        draw_terms = {
            chess.Termination.STALEMATE: "result_stalemate",
            chess.Termination.INSUFFICIENT_MATERIAL: "result_insufficient",
            chess.Termination.SEVENTYFIVE_MOVES: "result_75",
            chess.Termination.FIFTY_MOVES: "result_50",
            chess.Termination.THREEFOLD_REPETITION: "result_threefold",
            chess.Termination.FIVEFOLD_REPETITION: "result_fivefold",
        }
        if term in draw_terms:
            return TEXT["fmt_draw"].format(term=TEXT[draw_terms[term]], score=TEXT["draw_score"])
        return f"{TEXT['draw']} {TEXT['draw_score']}"

    def parse_input(self, text: str):
        """解析 SAN 或 UCI，返回 (move, error)；错误时 move 为 None。"""
        t = text.strip()
        if not t:
            return None, TEXT["invalid_input"]

        move = None
        low = t.lower()
        if re.match(r"^[a-h][1-8][a-h][1-8][qrbn]?$", low):
            try:
                move = chess.Move.from_uci(low)
            except ValueError:
                move = None

        if move is None:
            try:
                move = self.board.parse_san(t)
            except ValueError:
                return None, TEXT["invalid_input"]

        if move not in self.board.legal_moves:
            return None, TEXT["invalid_move"]
        return move, None

    def move_between(self, from_sq: int, to_sq: int, promotion=None) -> chess.Move | None:
        for m in self.board.legal_moves:
            if m.from_square == from_sq and m.to_square == to_sq and m.promotion == promotion:
                return m
        return None

    def is_promotion(self, from_sq: int, to_sq: int) -> bool:
        piece = self.board.piece_at(from_sq)
        if piece is None or piece.piece_type != chess.PAWN:
            return False
        if chess.square_rank(to_sq) not in (0, 7):
            return False
        return any(m.from_square == from_sq and m.to_square == to_sq and m.promotion
                   for m in self.board.legal_moves)

    def undo(self):
        if not self.moves:
            return False, TEXT["no_moves_to_undo"]
        self.board.pop()
        self.moves.pop()
        self.sans.pop()
        self.resigned_by = None
        self.result_text = None
        return True, ""

    def new_game(self):
        self.board.reset()
        self.moves = []
        self.sans = []
        self.resigned_by = None
        self.result_text = None
        self.flipped = False

    def resign(self):
        if self.is_over():
            return False, TEXT["game_over"]
        self.resigned_by = self.board.turn
        self.refresh_text()
        return True, self.result_text or ""

    def _resign_text(self) -> str:
        loser = TEXT["white"] if self.resigned_by == chess.WHITE else TEXT["black"]
        winner = TEXT["black"] if self.resigned_by == chess.WHITE else TEXT["white"]
        score = TEXT["black_win_score"] if self.resigned_by == chess.WHITE else TEXT["white_win_score"]
        return TEXT["fmt_resign"].format(loser=loser, winner=winner, score=score)

    def refresh_text(self):
        """切换语言后重新生成结果文案。"""
        if self.resigned_by is not None:
            self.result_text = self._resign_text()
            return
        out = self.board.outcome(claim_draw=True)
        self.result_text = self._format_outcome(out) if out is not None else None

    def status(self) -> str:
        if self.result_text:
            return self.result_text
        if self.board.is_check():
            return TEXT["check"]
        return ""

    def captured_and_material(self):
        """返回 (白方被吃子类型列表, 黑方被吃子类型列表, 子力差 白-黑)。"""
        counts = {chess.WHITE: dict(INITIAL_COUNTS), chess.BLACK: dict(INITIAL_COUNTS)}
        material = {chess.WHITE: 0, chess.BLACK: 0}
        for sq in chess.SQUARES:
            piece = self.board.piece_at(sq)
            if piece is None:
                continue
            counts[piece.color][piece.piece_type] -= 1
            material[piece.color] += PIECE_VALUES[piece.piece_type]

        white_lost = []
        black_lost = []
        for pt, n in counts[chess.WHITE].items():
            white_lost.extend([pt] * n)
        for pt, n in counts[chess.BLACK].items():
            black_lost.extend([pt] * n)
        white_lost.sort(key=lambda p: -PIECE_VALUES[p])
        black_lost.sort(key=lambda p: -PIECE_VALUES[p])
        return white_lost, black_lost, material[chess.WHITE] - material[chess.BLACK]


# ---------------------------------------------------------------------------
# 6. UI 组件
# ---------------------------------------------------------------------------

class Button:
    def __init__(self, rect, label: str, bid: str, enabled: bool = True,
                 toggle: bool = False, toggled: bool = False):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.id = bid
        self.enabled = enabled
        self.toggle = toggle
        self.toggled = toggled

    def hit(self, pos) -> bool:
        return self.enabled and self.rect.collidepoint(pos)

    def draw(self, screen: pygame.Surface, font: pygame.font.Font, mouse_pos):
        if not self.enabled:
            base = (56, 54, 51)
        elif self.toggle and self.toggled:
            base = THEME["accent"]
        else:
            base = (66, 64, 60)

        if self.enabled and self.rect.collidepoint(mouse_pos) and not (self.toggle and self.toggled):
            base = tuple(min(255, c + 30) for c in base)

        pygame.draw.rect(screen, base, self.rect, border_radius=8)

        if not self.enabled:
            color = (120, 120, 116)
        elif self.toggle and self.toggled:
            color = (255, 255, 255)
        else:
            color = THEME["text"]
        text = font.render(self.label, True, color)
        screen.blit(text, text.get_rect(center=self.rect.center))


class TextInput:
    def __init__(self, rect):
        self.rect = pygame.Rect(rect)
        self.text = ""
        self.focused = False
        self.error_until = 0

    def flash_error(self):
        self.error_until = pygame.time.get_ticks() + 600

    def focus(self):
        if not self.focused:
            self.focused = True
            pygame.key.start_text_input()

    def blur(self):
        if self.focused:
            self.focused = False
            pygame.key.stop_text_input()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and self.focused:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
                return None
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return "submit"
            return None
        if event.type == pygame.TEXTINPUT and self.focused:
            self.text += event.text
            return None
        return None

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        pygame.draw.rect(screen, (24, 24, 22), self.rect, border_radius=6)
        now = pygame.time.get_ticks()
        if self.error_until and now < self.error_until:
            border = (220, 60, 60) if (now // 120) % 2 == 0 else (130, 60, 60)
        elif self.focused:
            border = THEME["accent"]
        else:
            border = (95, 95, 90)
        pygame.draw.rect(screen, border, self.rect, 2, border_radius=6)

        text = self.text if self.text else TEXT["input_placeholder"]
        color = THEME["text"] if self.text else (130, 130, 126)
        rendered = font.render(text, True, color)
        screen.set_clip(self.rect)
        screen.blit(rendered, (self.rect.x + 6, self.rect.y + (self.rect.h - rendered.get_height()) // 2))
        screen.set_clip(None)


class MoveList:
    def __init__(self, rect):
        self.rect = pygame.Rect(rect)
        self.sans: list[str] = []
        self.scroll = 0
        self.auto = True
        self.line_h = 22

    def set_moves(self, sans):
        self.sans = list(sans)
        self.scroll = self.max_scroll()
        self.auto = True

    def _lines(self):
        lines = []
        for i in range(0, len(self.sans), 2):
            lines.append((i // 2 + 1, self.sans[i], self.sans[i + 1] if i + 1 < len(self.sans) else ""))
        return lines

    def max_scroll(self) -> int:
        return max(0, len(self._lines()) * self.line_h - self.rect.h)

    def handle_wheel(self, event, mouse_pos):
        if not self.rect.collidepoint(mouse_pos):
            return
        self.auto = False
        self.scroll -= event.y * 24
        self.scroll = max(0, min(self.scroll, self.max_scroll()))
        if self.scroll >= self.max_scroll():
            self.auto = True

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        screen.set_clip(self.rect)
        y = self.rect.y - self.scroll
        for num, white_san, black_san in self._lines():
            num_text = font.render(f"{num}.", True, (150, 150, 146))
            screen.blit(num_text, (self.rect.x + 2, y))
            w_text = font.render(white_san, True, THEME["text"])
            screen.blit(w_text, (self.rect.x + 44, y))
            if black_san:
                b_text = font.render(black_san, True, THEME["text"])
                screen.blit(b_text, (self.rect.x + 120, y))
            y += self.line_h
        screen.set_clip(None)


class PromotionPicker:
    PROMO = [chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT]

    TITLE_H = 24

    def __init__(self):
        self.active = False
        self.from_sq = None
        self.to_sq = None
        self.color = chess.WHITE
        self.panel_rect = pygame.Rect(0, 0, 0, 0)
        self.title_rect = pygame.Rect(0, 0, 0, 0)
        self.options: list[tuple[pygame.Rect, int]] = []

    def open(self, from_sq, to_sq, color):
        self.active = True
        self.from_sq = from_sq
        self.to_sq = to_sq
        self.color = color

    def close(self):
        self.active = False
        self.options = []

    def layout(self, board_rect: pygame.Rect, cell: float, flipped: bool):
        cx, cy = square_center(self.to_sq, board_rect, cell, flipped)
        pw = cell * 3.4
        title_h = self.TITLE_H
        ph = cell * 1.05 + title_h
        if cy <= board_rect.centery:
            py = cy + cell * 0.9
        else:
            py = cy - cell * 0.9 - ph
        px = max(board_rect.x, min(cx - pw / 2, board_rect.right - pw))
        py = max(board_rect.y + 2, min(py, board_rect.bottom - ph - 2))
        self.panel_rect = pygame.Rect(int(px), int(py), int(pw), int(ph))
        self.title_rect = pygame.Rect(self.panel_rect.x + 8, self.panel_rect.y + 2,
                                      self.panel_rect.w - 16, title_h - 4)

        slot = pw / 4
        row_y = py + title_h
        row_h = ph - title_h
        self.options = []
        for i, pt in enumerate(self.PROMO):
            rect = pygame.Rect(int(px + i * slot), int(row_y), int(slot), int(row_h))
            self.options.append((rect, pt))

    def option_at(self, pos) -> int | None:
        for rect, pt in self.options:
            if rect.collidepoint(pos):
                return pt
        return None


class ResultOverlay:
    def __init__(self):
        self.rect = pygame.Rect(0, 0, 0, 0)
        self.panel_rect = pygame.Rect(0, 0, 0, 0)
        self.button_rect = pygame.Rect(0, 0, 0, 0)
        self.close_rect = pygame.Rect(0, 0, 0, 0)

    def layout(self, board_rect: pygame.Rect):
        self.rect = pygame.Rect(board_rect)
        pw = max(220, min(380, board_rect.w - 60))
        ph = 156
        self.panel_rect = pygame.Rect(board_rect.centerx - pw // 2,
                                      board_rect.centery - ph // 2, pw, ph)
        gap = 10
        bw = (pw - 40 - gap) // 2
        by = self.panel_rect.bottom - 56
        self.button_rect = pygame.Rect(self.panel_rect.x + 20, by, bw, 40)
        self.close_rect = pygame.Rect(self.panel_rect.right - 20 - bw, by, bw, 40)

    def new_game_clicked(self, pos) -> bool:
        return self.button_rect.collidepoint(pos)

    def close_clicked(self, pos) -> bool:
        return self.close_rect.collidepoint(pos)

    def draw(self, screen: pygame.Surface, result_text: str,
             font_large: pygame.font.Font, font_medium: pygame.font.Font):
        shade = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        shade.fill((0, 0, 0, 168))
        screen.blit(shade, self.rect)

        pygame.draw.rect(screen, (44, 44, 42), self.panel_rect, border_radius=12)
        title = font_large.render(result_text, True, THEME["text"])
        screen.blit(title, title.get_rect(center=(self.panel_rect.centerx, self.panel_rect.y + 48)))

        pygame.draw.rect(screen, THEME["accent"], self.button_rect, border_radius=8)
        label = font_medium.render(TEXT["new_game"], True, (255, 255, 255))
        screen.blit(label, label.get_rect(center=self.button_rect.center))

        pygame.draw.rect(screen, (66, 64, 60), self.close_rect, border_radius=8)
        close_label = font_medium.render(TEXT["close"], True, THEME["text"])
        screen.blit(close_label, close_label.get_rect(center=self.close_rect.center))


# ---------------------------------------------------------------------------
# 绘制辅助（半透明 / 抗锯齿圆）
# ---------------------------------------------------------------------------

def draw_ring_aa(surf: pygame.Surface, cx: int, cy: int, radius: int, thickness: int, color):
    thickness = max(2, thickness)
    for i in range(thickness):
        pygame.gfxdraw.aacircle(surf, cx, cy, radius - thickness // 2 + i, color)


def draw_glow(surf: pygame.Surface, cx: int, cy: int, max_radius: int, color):
    steps = 24
    for i in range(steps, 0, -1):
        r = int(max_radius * i / steps)
        alpha = int(color[3] * (steps - i) / steps)
        if alpha <= 0:
            continue
        pygame.gfxdraw.filled_circle(surf, cx, cy, r, (color[0], color[1], color[2], alpha))


# ---------------------------------------------------------------------------
# 7. App：主循环 + 输入状态机
# ---------------------------------------------------------------------------

class App:
    def __init__(self, size=(1000, 700)):
        pygame.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode(size, pygame.RESIZABLE)
        pygame.display.set_caption(TEXT["window_title"])
        self.clock = pygame.time.Clock()

        self.game = Game()
        self.layout = Layout(size[0], size[1])
        self.piece_cache: dict = {}

        self._init_fonts()
        self._init_ui()

        self.state = "IDLE"  # IDLE / SELECTED / DRAGGING / PROMOTING / GAME_OVER
        self.selected: int | None = None
        self.pending_drag = False
        self.dragging = False
        self.drag_from: int | None = None
        self.drag_piece: chess.Piece | None = None
        self.drag_pos = (0, 0)
        self.press_pos = (0, 0)
        self.press_sq: int | None = None
        self.status_msg = ""
        self.resign_armed = False
        self.resign_armed_until = 0
        self.result_dismissed = False
        self.dirty = True

    # ---- 字体 / UI 初始化 ----

    def _init_fonts(self):
        self.font_chain = FontChain(build_font_paths())
        self.piece_chain = FontChain(build_piece_paths())
        self.cjk_available = self.font_chain.covers("中")
        self.lang = "zh" if self.cjk_available else "en"
        set_text(self.lang)
        self._rebuild_fonts()

    def _rebuild_fonts(self):
        base = max(13, min(19, int(self.layout.sidebar.w / 17)))
        self.font_small = self._make_font(base)
        self.font_medium = self._make_font(base + 3)
        self.font_large = self._make_font(base + 8)

    def _make_font(self, size: int) -> UiFont:
        return UiFont(self.font_chain, size)

    def _init_ui(self):
        L = self.layout
        self.btn_new = Button(L.btn_new, TEXT["new_game"], "new")
        self.btn_undo = Button(L.btn_undo, TEXT["undo"], "undo")
        self.btn_flip = Button(L.btn_flip, TEXT["flip"], "flip")
        self.btn_resign = Button(L.btn_resign, TEXT["resign"], "resign")
        self.btn_auto = Button(L.auto_btn, TEXT["auto_flip"], "auto", toggle=True, toggled=False)
        self.btn_lang = Button(L.lang_rect, "EN", "lang", enabled=self.cjk_available)
        self.buttons = [self.btn_new, self.btn_undo, self.btn_flip,
                        self.btn_resign, self.btn_auto, self.btn_lang]

        self.text_input = TextInput(L.input_rect)
        self.movelist = MoveList(L.movelist_rect)
        self.picker = PromotionPicker()
        self.overlay = ResultOverlay()

    def _relayout(self):
        L = self.layout
        self.btn_new.rect = L.btn_new
        self.btn_undo.rect = L.btn_undo
        self.btn_flip.rect = L.btn_flip
        self.btn_resign.rect = L.btn_resign
        self.btn_auto.rect = L.auto_btn
        self.btn_lang.rect = L.lang_rect
        self.text_input.rect = L.input_rect
        self.movelist.rect = L.movelist_rect

    def piece_image(self, size: int, piece_type: int, color: bool) -> pygame.Surface:
        key = (int(size), piece_type, color)
        img = self.piece_cache.get(key)
        if img is None:
            img = render_piece(int(size), piece_type, color, self.piece_chain)
            self.piece_cache[key] = img
        return img

    # ---- 主循环 ----

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break
                self.handle_event(event)

            self._expire_timers()

            if self.dirty:
                self.draw()
                pygame.display.flip()
                self.dirty = False
            else:
                pygame.time.wait(8)
            self.clock.tick(60)

        pygame.quit()

    def _expire_timers(self):
        now = pygame.time.get_ticks()
        if self.text_input.error_until and now >= self.text_input.error_until:
            self.text_input.error_until = 0
            self.dirty = True
        if self.resign_armed and now >= self.resign_armed_until:
            self.resign_armed = False
            self.dirty = True

    # ---- 事件 ----

    def handle_event(self, event):
        self.dirty = True
        if event.type == pygame.VIDEORESIZE:
            self._resize(event.w, event.h)
        elif event.type == pygame.KEYDOWN:
            sig = self.text_input.handle_event(event)
            if sig == "submit":
                self.submit_input()
            else:
                self._keydown_global(event)
        elif event.type == pygame.TEXTINPUT:
            self.text_input.handle_event(event)
        elif event.type == pygame.MOUSEWHEEL:
            self.movelist.handle_wheel(event, pygame.mouse.get_pos())
        elif event.type == pygame.MOUSEBUTTONDOWN:
            self._mousedown(event)
        elif event.type == pygame.MOUSEBUTTONUP:
            self._mouseup(event)
        elif event.type == pygame.MOUSEMOTION:
            self._mousemotion(event)

    def _resize(self, w: int, h: int):
        self.screen = pygame.display.set_mode((w, h), pygame.RESIZABLE)
        self.layout.compute(w, h)
        self._relayout()
        self.piece_cache.clear()
        self._rebuild_fonts()

    def _keydown_global(self, event):
        ctrl = bool(event.mod & pygame.KMOD_CTRL)
        focused = self.text_input.focused

        if event.key == pygame.K_ESCAPE:
            if focused:
                self.text_input.blur()
            elif self.picker.active:
                self.picker.close()
                self.state = "IDLE"
                self.selected = None
            elif self.game.is_over() and not self.result_dismissed:
                self.result_dismissed = True
            elif self.state in ("SELECTED", "DRAGGING"):
                self.state = "IDLE"
                self.selected = None
                self.dragging = False
                self.pending_drag = False
            return

        if focused:
            if ctrl and event.key == pygame.K_z:
                self.do_undo()
            elif ctrl and event.key == pygame.K_n:
                self.do_new_game()
            return

        if ctrl:
            if event.key == pygame.K_z:
                self.do_undo()
            elif event.key == pygame.K_n:
                self.do_new_game()
            return

        if event.key == pygame.K_f:
            self.do_flip()

    def _mousedown(self, event):
        if event.button != 1:
            return
        pos = event.pos
        L = self.layout

        # 终局浮层：响应「新对局」/「关闭」；关闭后只允许侧栏操作
        if self.game.is_over():
            if not self.result_dismissed:
                self.overlay.layout(L.board_rect)
                if self.overlay.new_game_clicked(pos):
                    self.do_new_game()
                elif self.overlay.close_clicked(pos):
                    self.result_dismissed = True
                return
            if L.input_rect.collidepoint(pos):
                self.text_input.focus()
                return
            if self.text_input.focused:
                self.text_input.blur()
            for btn in self.buttons:
                if btn.hit(pos):
                    self.on_button(btn.id)
                    return
            return

        # 升变浮层：选子或点外部取消
        if self.picker.active:
            self.picker.layout(L.board_rect, L.sq, self.game.flipped)
            pt = self.picker.option_at(pos)
            if pt is not None:
                self.confirm_promotion(pt)
            else:
                self.picker.close()
                self.state = "IDLE"
                self.selected = None
            return

        # 输入框焦点
        if L.input_rect.collidepoint(pos):
            self.text_input.focus()
            return
        if self.text_input.focused:
            self.text_input.blur()

        # 侧栏按钮
        for btn in self.buttons:
            if btn.hit(pos):
                self.on_button(btn.id)
                return

        # 棋盘
        if L.board_rect.collidepoint(pos):
            sq = square_at(pos, L.board_rect, L.sq, self.game.flipped)
            if sq is not None:
                self._board_press(sq, pos)
        else:
            self.selected = None
            if self.state in ("SELECTED", "DRAGGING"):
                self.state = "IDLE"

    def _board_press(self, sq: int, pos):
        piece = self.game.board.piece_at(sq)
        if piece is not None and piece.color == self.game.board.turn and not self.game.is_over():
            self.press_pos = pos
            self.press_sq = sq
            self.drag_from = sq
            self.drag_piece = piece
            self.drag_pos = pos
            self.pending_drag = True
            self.dragging = False
        else:
            self._click_square(sq)

    def _mousemotion(self, event):
        if self.pending_drag and pygame.mouse.get_pressed()[0]:
            if math.hypot(event.pos[0] - self.press_pos[0], event.pos[1] - self.press_pos[1]) > 5:
                self.dragging = True
                self.pending_drag = False
                self.selected = self.drag_from
                self.state = "DRAGGING"
        if self.dragging:
            self.drag_pos = event.pos

    def _mouseup(self, event):
        if event.button != 1:
            return
        if self.pending_drag:
            self.pending_drag = False
            self.dragging = False
            self._click_square(self.press_sq)
            return
        if self.dragging:
            self.dragging = False
            sq = square_at(event.pos, self.layout.board_rect, self.layout.sq, self.game.flipped)
            if sq is None:
                self.selected = None
                self.state = "IDLE"
            else:
                self.attempt_move(self.drag_from, sq)

    def _click_square(self, sq: int):
        piece = self.game.board.piece_at(sq)
        if piece is not None and piece.color == self.game.board.turn:
            if self.selected == sq:
                self.selected = None
                self.state = "IDLE"
            else:
                self.selected = sq
                self.state = "SELECTED"
        elif self.selected is not None:
            self.attempt_move(self.selected, sq)
        else:
            self.selected = None
            self.state = "IDLE"

    # ---- 动作 ----

    def attempt_move(self, from_sq: int, to_sq: int):
        if self.game.is_over():
            return
        if self.game.is_promotion(from_sq, to_sq):
            self.picker.open(from_sq, to_sq, self.game.board.turn)
            self.state = "PROMOTING"
            self.selected = None
            self.pending_drag = False
            self.dragging = False
            self.drag_piece = None
            self.drag_from = None
            return

        move = self.game.move_between(from_sq, to_sq)
        if move is not None:
            ok, msg = self.game.try_move(move)
            self.status_msg = "" if ok else msg
            self.after_move()
        else:
            self.selected = None
            self.state = "IDLE"

    def confirm_promotion(self, piece_type: int):
        move = self.game.move_between(self.picker.from_sq, self.picker.to_sq, piece_type)
        self.picker.close()
        if move is not None:
            ok, msg = self.game.try_move(move)
            self.status_msg = "" if ok else msg
            self.after_move()
        else:
            self.selected = None
            self.state = "IDLE"

    def after_move(self):
        self.selected = None
        self.pending_drag = False
        self.dragging = False
        self.drag_from = None
        self.drag_piece = None
        self.movelist.set_moves(self.game.sans)
        self.result_dismissed = False
        self.state = "GAME_OVER" if self.game.is_over() else "IDLE"

    def submit_input(self):
        text = self.text_input.text.strip()
        if not text:
            return
        move, err = self.game.parse_input(text)
        if err:
            self.text_input.flash_error()
            self.status_msg = err
            return
        ok, msg = self.game.try_move(move)
        if ok:
            self.text_input.text = ""
            self.status_msg = ""
            self.after_move()
        else:
            self.text_input.flash_error()
            self.status_msg = msg

    def on_button(self, bid: str):
        if bid == "new":
            self.do_new_game()
        elif bid == "undo":
            self.do_undo()
        elif bid == "flip":
            self.do_flip()
        elif bid == "resign":
            self.do_resign()
        elif bid == "auto":
            self.game.auto_flip = not self.game.auto_flip
            self.btn_auto.toggled = self.game.auto_flip
        elif bid == "lang":
            self.toggle_language()

    def toggle_language(self):
        if not self.cjk_available:
            return
        self.lang = "en" if self.lang == "zh" else "zh"
        set_text(self.lang)
        pygame.display.set_caption(TEXT["window_title"])
        self._refresh_labels()
        self.game.refresh_text()
        self.status_msg = ""

    def _refresh_labels(self):
        self.btn_new.label = TEXT["new_game"]
        self.btn_undo.label = TEXT["undo"]
        self.btn_flip.label = TEXT["flip"]
        self.btn_resign.label = TEXT["resign"]
        self.btn_auto.label = TEXT["auto_flip"]
        self.btn_lang.label = "EN" if self.lang == "zh" else "中文"

    def do_flip(self):
        self.game.flipped = not self.game.flipped

    def do_new_game(self):
        self.game.new_game()
        self._reset_after_action()

    def do_undo(self):
        ok, msg = self.game.undo()
        if ok:
            self._reset_after_action()
        else:
            self.status_msg = msg

    def do_resign(self):
        now = pygame.time.get_ticks()
        if not self.resign_armed:
            self.resign_armed = True
            self.resign_armed_until = now + 3000
            return
        if now < self.resign_armed_until:
            ok, msg = self.game.resign()
            self.resign_armed = False
            if ok:
                self.status_msg = ""
                self.after_move()
            else:
                self.status_msg = msg
        else:
            self.resign_armed = True
            self.resign_armed_until = now + 3000

    def _reset_after_action(self):
        self.selected = None
        self.pending_drag = False
        self.dragging = False
        self.drag_from = None
        self.drag_piece = None
        self.picker.close()
        self.status_msg = ""
        self.resign_armed = False
        self.result_dismissed = False
        self.movelist.set_moves(self.game.sans)
        self.state = "IDLE"

    # ---- 绘制 ----

    def draw(self):
        self.screen.fill(THEME["bg"])
        self._update_buttons()
        self.draw_board(self.screen)
        self.draw_sidebar(self.screen)
        if self.picker.active:
            self.draw_picker(self.screen)
        if self.game.is_over() and not self.result_dismissed:
            self.overlay.layout(self.layout.board_rect)
            self.overlay.draw(self.screen, self.game.result_text or "", self.font_large, self.font_medium)

    def _update_buttons(self):
        now = pygame.time.get_ticks()
        self.btn_undo.enabled = bool(self.game.moves)
        self.btn_resign.enabled = not self.game.is_over()
        self.btn_auto.toggled = self.game.auto_flip
        self.btn_resign.label = TEXT["confirm_resign"] if (self.resign_armed and now < self.resign_armed_until) else TEXT["resign"]
        self.btn_lang.label = "EN" if self.lang == "zh" else "中文"
        self.btn_lang.enabled = self.cjk_available

    def draw_board(self, screen: pygame.Surface):
        board = self.game.board
        rect = self.layout.board_rect
        cell = self.layout.sq
        flipped = self.game.flipped

        for r in range(8):
            for c in range(8):
                color = THEME["light"] if (r + c) % 2 == 0 else THEME["dark"]
                pygame.draw.rect(screen, color,
                                 pygame.Rect(rect.x + c * cell, rect.y + r * cell, cell, cell))

        overlay = pygame.Surface(rect.size, pygame.SRCALPHA)

        # 将军光晕 / 将杀的红色棋格（先画，避免盖住黄色高亮）
        if board.is_checkmate():
            king_sq = board.king(board.turn)
            if king_sq is not None:
                sr = square_screen_rect(king_sq, rect, cell, flipped)
                pygame.draw.rect(overlay, (200, 40, 40, 120),
                                 pygame.Rect(sr.x - rect.x, sr.y - rect.y, sr.w, sr.h))
        elif board.is_check() and not self.game.is_over():
            king_sq = board.king(board.turn)
            if king_sq is not None:
                cx, cy = square_center(king_sq, rect, cell, flipped)
                draw_glow(overlay, int(cx - rect.x), int(cy - rect.y), int(cell * 0.85), THEME["check_glow"])

        # 上一步起止格
        if self.game.moves:
            last = self.game.moves[-1]
            for sq in (last.from_square, last.to_square):
                sr = square_screen_rect(sq, rect, cell, flipped)
                pygame.draw.rect(overlay, THEME["last_move"],
                                 pygame.Rect(sr.x - rect.x, sr.y - rect.y, sr.w, sr.h))

        # 选中格
        if self.selected is not None and not self.dragging:
            sr = square_screen_rect(self.selected, rect, cell, flipped)
            pygame.draw.rect(overlay, THEME["selected"],
                             pygame.Rect(sr.x - rect.x, sr.y - rect.y, sr.w, sr.h))

        # 可走提示
        hint_from = self.drag_from if self.dragging else self.selected
        if hint_from is not None and not self.game.is_over():
            for move in board.legal_moves:
                if move.from_square != hint_from:
                    continue
                cx, cy = square_center(move.to_square, rect, cell, flipped)
                lx, ly = int(cx - rect.x), int(cy - rect.y)
                if board.piece_at(move.to_square) is not None:
                    draw_ring_aa(overlay, lx, ly, int(cell * 0.42), max(2, int(cell * 0.08)), THEME["hint_ring"])
                else:
                    r = max(3, int(cell * 0.15))
                    pygame.gfxdraw.filled_circle(overlay, lx, ly, r, THEME["hint_dot"])
                    pygame.gfxdraw.aacircle(overlay, lx, ly, r, THEME["hint_dot"])

        screen.blit(overlay, rect)
        self.draw_coordinates(screen)

        # 棋子
        for sq in chess.SQUARES:
            piece = board.piece_at(sq)
            if piece is None:
                continue
            if self.dragging and sq == self.drag_from:
                ghost = self.piece_image(int(cell), piece.piece_type, piece.color).copy()
                ghost.set_alpha(90)
                cx, cy = square_center(sq, rect, cell, flipped)
                screen.blit(ghost, (int(cx - cell / 2), int(cy - cell / 2)))
            else:
                img = self.piece_image(int(cell), piece.piece_type, piece.color)
                cx, cy = square_center(sq, rect, cell, flipped)
                screen.blit(img, (int(cx - cell / 2), int(cy - cell / 2)))

        # 拖动中的棋子
        if self.dragging and self.drag_piece is not None:
            img = self.piece_image(int(cell), self.drag_piece.piece_type, self.drag_piece.color)
            screen.blit(img, (int(self.drag_pos[0] - cell / 2), int(self.drag_pos[1] - cell / 2)))

    def draw_coordinates(self, screen: pygame.Surface):
        rect = self.layout.board_rect
        cell = self.layout.sq
        flipped = self.game.flipped
        font = self.font_small

        for c in range(8):
            file_idx = (7 - c) if flipped else c
            text = font.render(chr(ord("a") + file_idx), True, THEME["text"])
            screen.blit(text, (rect.x + int(c * cell + cell / 2 - text.get_width() / 2), rect.bottom + 3))

        for r in range(8):
            rank_idx = r if flipped else (7 - r)
            text = font.render(str(rank_idx + 1), True, THEME["text"])
            screen.blit(text, (rect.x - text.get_width() - 8,
                               rect.y + int(r * cell + cell / 2 - text.get_height() / 2)))

    def draw_sidebar(self, screen: pygame.Surface):
        side = self.layout.sidebar
        pygame.draw.rect(screen, THEME["sidebar"], side, border_radius=10)

        # 行棋方指示
        turn = self.game.board.turn
        dot_color = (240, 240, 240) if turn == chess.WHITE else (30, 30, 30)
        tr = self.layout.turn_rect
        pygame.draw.circle(screen, dot_color, (tr.x + 9, tr.centery), 8)
        pygame.draw.circle(screen, (120, 120, 120), (tr.x + 9, tr.centery), 8, 1)
        turn_text = self.font_medium.render(TEXT["white"] if turn == chess.WHITE else TEXT["black"], True, THEME["text"])
        screen.blit(turn_text, (tr.x + 26, tr.y))

        # 状态栏
        status = self.status_msg if self.status_msg else self.game.status()
        if self.status_msg:
            status_color = THEME["accent"]
        elif self.game.board.is_check() and not self.game.is_over():
            status_color = (230, 92, 80)
        else:
            status_color = THEME["text"]
        status_text = self.font_small.render(status, True, status_color)
        screen.blit(status_text, (self.layout.status_rect.x, self.layout.status_rect.y))

        self.draw_captured(screen, self.layout.captured_rect)
        self.movelist.draw(screen, self.font_small)

        mouse = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.draw(screen, self.font_medium, mouse)

        self.text_input.draw(screen, self.font_medium)

    def draw_captured(self, screen: pygame.Surface, rect: pygame.Rect):
        white_lost, black_lost, diff = self.game.captured_and_material()
        self._draw_captured_row(screen, rect, rect.y, TEXT["white"], white_lost, chess.WHITE)
        self._draw_captured_row(screen, rect, rect.y + 24, TEXT["black"], black_lost, chess.BLACK)

        if diff > 0:
            mat = f"{TEXT['material']} +{diff}"
        elif diff < 0:
            mat = f"{TEXT['material']} {diff}"
        else:
            mat = f"{TEXT['material']} 0"
        text = self.font_small.render(mat, True, THEME["accent"])
        screen.blit(text, (rect.x, rect.y + 50))

    def _draw_captured_row(self, screen, rect: pygame.Rect, y, label, types, color):
        text = self.font_small.render(label, True, THEME["text"])
        screen.blit(text, (rect.x, y + 2))
        if not types:
            return
        gx = rect.x + text.get_width() + 8
        avail = rect.right - gx
        size, step = 20, 25
        if len(types) * step > avail:  # 吃子多时缩小，避免溢出侧栏
            step = max(11, avail // len(types))
            size = step - 4
        for pt in types:
            plate = pygame.Rect(gx - 1, y - 1, size + 2, size + 2)
            pygame.draw.rect(screen, (68, 66, 62), plate, border_radius=4)
            img = self.piece_image(size, pt, color)
            screen.blit(img, (plate.x + 1, plate.y + 1))
            gx += step

    def draw_picker(self, screen: pygame.Surface):
        picker = self.picker
        picker.layout(self.layout.board_rect, self.layout.sq, self.game.flipped)
        pygame.draw.rect(screen, (34, 34, 32), picker.panel_rect, border_radius=8)
        pygame.draw.rect(screen, THEME["accent"], picker.panel_rect, 2, border_radius=8)
        pygame.draw.line(screen, (70, 68, 64),
                         (picker.panel_rect.x + 6, picker.title_rect.bottom),
                         (picker.panel_rect.right - 6, picker.title_rect.bottom))

        title = self.font_small.render(TEXT["promotion"], True, THEME["text"])
        screen.blit(title, title.get_rect(center=picker.title_rect.center))

        for rect, pt in picker.options:
            img = self.piece_image(int(min(rect.w, rect.h) * 0.86), pt, picker.color)
            screen.blit(img, img.get_rect(center=rect.center))


# ---------------------------------------------------------------------------
# 8. selftest()
# ---------------------------------------------------------------------------

def selftest():
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.font.init()

    def parse_and_move(game: Game, text: str):
        move, err = game.parse_input(text)
        assert err is None, f"{text} 解析失败: {err}"
        ok, msg = game.try_move(move)
        assert ok, f"{text} 走子失败: {msg}"

    # 愚人杀 f3 e5 g4 Qh4 -> 将死，0-1
    g = Game()
    for mv in ["f3", "e5", "g4", "Qh4"]:
        parse_and_move(g, mv)
    assert g.board.is_checkmate()
    assert g.result_text is not None and "0-1" in g.result_text

    # FEN 逼和
    g2 = Game()
    g2.board = chess.Board("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
    out = g2.board.outcome(claim_draw=True)
    assert out is not None and out.termination == chess.Termination.STALEMATE

    # 输入解析
    g3 = Game()
    for t in ["e2e4", "Nf3", "e4"]:
        move, err = g3.parse_input(t)
        assert err is None and move is not None, t

    for t in ["0-0", "O-O"]:
        tmp = Game()
        tmp.board = chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        move, err = tmp.parse_input(t)
        assert err is None and move is not None, t

    gp = Game()
    gp.board = chess.Board("7k/4P3/8/8/8/8/8/4K3 w - - 0 1")
    move, err = gp.parse_input("e7e8q")
    assert err is None and move.promotion == chess.QUEEN

    g4 = Game()
    for t in ["e9", "Qxq9"]:
        move, err = g4.parse_input(t)
        assert move is None and err, t
    move, err = g4.parse_input("Ra8")
    assert move is None and err

    # 升变经 try_move 生效
    g5 = Game()
    g5.board = chess.Board("4k3/P7/8/8/8/8/8/4K3 w - - 0 1")
    ok, msg = g5.try_move(chess.Move.from_uci("a7a8q"))
    assert ok, msg
    promoted = g5.board.piece_at(chess.A8)
    assert promoted is not None and promoted.piece_type == chess.QUEEN

    # 64 格像素 <-> 格 往返一致（翻转/不翻转）
    rect = pygame.Rect(0, 0, 800, 800)
    cell = 100.0
    for flipped in (False, True):
        for sq in chess.SQUARES:
            center = square_center(sq, rect, cell, flipped)
            back = square_at(center, rect, cell, flipped)
            assert back == sq, (sq, flipped, center, back)

    # 认输后对局结束并拒绝后续走子
    g6 = Game()
    ok, _ = g6.resign()
    assert ok and g6.is_over()
    ok2, _ = g6.try_move(chess.Move.from_uci("e2e4"))
    assert not ok2

    # 悔棋后 board.fen() 恢复
    g7 = Game()
    fen0 = g7.board.fen()
    parse_and_move(g7, "e4")
    g7.undo()
    assert g7.board.fen() == fen0

    # dummy 驱动下构建 App 并渲染一帧（覆盖字体回退路径）
    app = App((900, 640))
    app.draw()
    pygame.display.flip()

    # 中英切换按钮
    assert app.lang in ("zh", "en")
    if app.cjk_available:
        assert app.lang == "zh" and app.btn_lang.enabled
        app.toggle_language()
        assert app.lang == "en" and TEXT["flip"] == TEXT_EN["flip"]
        assert app.btn_new.label == TEXT_EN["new_game"]
        app.draw()
        app.toggle_language()
        assert app.lang == "zh" and TEXT["flip"] == TEXT_ZH["flip"]
        assert app.btn_new.label == TEXT_ZH["new_game"]
        app.draw()
    else:
        assert app.lang == "en" and not app.btn_lang.enabled
    pygame.display.flip()

    # 终局文案随语言刷新
    set_text("zh")
    gl = Game()
    for mv in ["f3", "e5", "g4", "Qh4"]:
        m, _ = gl.parse_input(mv)
        gl.try_move(m)
    text_zh = gl.result_text
    set_text("en")
    gl.refresh_text()
    assert gl.result_text != text_zh and "0-1" in gl.result_text
    set_text("zh")

    # 显式覆盖无字形字体时的程序绘制回退
    fallback = render_piece(60, chess.KING, True, None)
    assert fallback.get_size() == (60, 60)
    fallback_black = render_piece_fallback(60, chess.QUEEN, False, None)
    assert fallback_black.get_size() == (60, 60)

    # 字体链逐字回退：中英混排均能渲染，且不裁切（含负 descent 字体）
    chain = app.font_chain
    assert chain.covers("中") == app.cjk_available
    assert chain.covers("e")
    f = UiFont(chain, 20)
    mixed = f.render("白方胜 1-0 — ½-½", True, (255, 255, 255))
    assert mixed.get_width() > 0 and mixed.get_height() > 0
    assert f.get_height() > 0
    assert f.render("EN", True, (255, 255, 255)).get_height() >= f.get_height() - 6

    # 字体链缺字时：中文判定为不可用、棋子退回程序绘制
    bare = FontChain([pygame.font.get_default_font()])
    assert not bare.covers("中")
    assert render_piece(40, chess.KNIGHT, False, bare).get_size() == (40, 40)
    assert UiFont(bare, 16).render("e4", True, (255, 255, 255)).get_width() > 0

    # 首个字体缺字时自动使用链中后续字体（逐字符回退）
    cjk_path = next((p for p, _fn in chain._fonts(20) if chain._covers(p, "中")), None)
    if cjk_path:
        chained = FontChain([pygame.font.get_default_font(), cjk_path])
        assert len(UiFont(chained, 16).runs("A中")) == 2

    print("OK")


# ---------------------------------------------------------------------------
# 9. main()
# ---------------------------------------------------------------------------

def main():
    if os.name == "nt":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    if "--selftest" in sys.argv:
        selftest()
    else:
        App().run()


if __name__ == "__main__":
    main()
