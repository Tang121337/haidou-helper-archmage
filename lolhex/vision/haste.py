"""纯截屏识别对局底部属性栏的「技能急速」数值。

只使用本地画面与现有 RapidOCR 实例：不连接 2999 接口、不连接 LCU、不读内存。
结构锚定（避免误读计分板/伤害/聊天里的数字）：
- 英雄属性栏固定为 2 列 × 4 行：
    左列第 3 行：攻击速度（小数，如 0.84）
    左列第 4 行：暴击几率（百分数，如 0% / 25%）
    右列第 3 行：技能急速（整数，如 0 / 115，沙漏图标有时会被拼到数字前面如「区115」）
    右列第 4 行：移动速度（整数，如 325）
"""

from __future__ import annotations

import re

from .ocr import OCR, TextLine

_DEC_RE = re.compile(r"^\d+\.\d+$")
_PCT_RE = re.compile(r"^\d+%$")
_TRAILING_INT_RE = re.compile(r"(\d{1,3})$")
_PURE_INT_RE = re.compile(r"^\d{1,3}$")


def stat_panel_region(width: int, height: int) -> tuple[int, int, int, int]:
    """根据游戏客户区宽高计算底部属性栏的截屏裁剪框 (x0, y0, x1, y1)。

    以画面底边中轴为锚点按高度比例外扩，兼容 16:9 / 16:10 / 带鱼屏及不同 HUD 缩放。
    """
    cx = width / 2.0
    x0 = max(0, int(cx - 0.50 * height))
    x1 = min(width, int(cx - 0.08 * height))
    y0 = max(0, int(0.82 * height))
    y1 = height
    if x1 <= x0 or y1 <= y0:
        return (0, 0, 0, 0)
    return (x0, y0, x1, y1)


def _strip_haste_text(text: str) -> int | None:
    s = str(text or "").strip().replace(" ", "")
    if not s:
        return None
    if _PURE_INT_RE.fullmatch(s):
        return int(s)
    # 沙漏图标偶尔会被 OCR 误拼到数字前面（如「区115」「X0」）；仅允许前面带非数字字符
    m = re.fullmatch(r"[^\d.%+-]+(\d{1,3})", s)
    if m:
        return int(m.group(1))
    return None


def parse_haste_lines(lines: list[TextLine], crop_img=None, recognize=None) -> int | None:
    """从底部属性栏的 OCR 文本行中定位并解析「技能急速」。"""
    if not lines:
        return None
    as_candidates = [ln for ln in lines if _DEC_RE.fullmatch(ln.text.strip().replace(" ", ""))]
    if not as_candidates:
        return None

    for as_line in as_candidates:
        lh = max(10, as_line.h)
        # 左列第 4 行：暴击（百分数），位于攻速正下方约 1 个行距处
        pct_hits = [
            ln for ln in lines
            if _PCT_RE.fullmatch(ln.text.strip().replace(" ", ""))
            and abs(ln.cx - as_line.cx) <= max(45, lh * 2.5)
            and 0.4 * lh <= (ln.cy - as_line.cy) <= 2.6 * lh
        ]
        if not pct_hits:
            continue

        # 右列与攻速同行（第 3 行）：技能急速
        row_hits = [
            ln for ln in lines
            if ln is not as_line
            and abs(ln.cy - as_line.cy) <= max(8, lh * 0.65)
            and ln.cx > as_line.cx + max(25, lh * 1.8)
        ]
        if not row_hits:
            continue
        # 优先选离左列最近的一格（避开更右侧头像/等级或装备数字）
        row_hits.sort(key=lambda ln: ln.cx)
        target = row_hits[0]

        # 参考右列上下行（AP / MR / 移速）的右对齐数字区域，排除被并进 bbox 的沙漏图标
        val = _strip_haste_text(target.text)
        col_nums = [
            ln for ln in lines
            if ln is not target
            and _PURE_INT_RE.fullmatch(ln.text.strip().replace(" ", ""))
            and abs(ln.box[2] - target.box[2]) <= max(16, lh * 1.0)
            and abs(ln.cy - target.cy) <= max(90, lh * 4.5)
        ]
        if col_nums and crop_img is not None and recognize is not None:
            num_left = min(ln.box[0] for ln in col_nums)
            if target.box[0] < num_left - max(6, lh * 0.35):
                x0 = max(0, int(num_left) - 2)
                x1 = min(crop_img.shape[1], int(target.box[2]) + 3)
                y0 = max(0, int(target.box[1]) - 2)
                y1 = min(crop_img.shape[0], int(target.box[3]) + 2)
                if x1 > x0 + 6 and y1 > y0 + 6:
                    sub = recognize(crop_img[y0:y1, x0:x1])
                    if sub:
                        m = _TRAILING_INT_RE.search(str(sub[0]).strip().replace(" ", ""))
                        if m and _PURE_INT_RE.fullmatch(str(sub[0]).strip().replace(" ", "")):
                            sub_val = int(m.group(1))
                            if 0 <= sub_val <= 999:
                                return sub_val

        if val is not None and 0 <= val <= 999:
            return val
    return None


def read_haste_from_crop(crop_img, ocr=None) -> int | None:
    if crop_img is None or getattr(crop_img, "size", 0) == 0:
        return None
    ocr = ocr or OCR.get()
    lines = ocr.detect(crop_img)
    recognize = getattr(ocr, "recognize", None)
    return parse_haste_lines(lines, crop_img=crop_img, recognize=recognize)


def read_haste(frame_img, ocr=None) -> int | None:
    if frame_img is None or getattr(frame_img, "size", 0) == 0:
        return None
    h, w = frame_img.shape[:2]
    x0, y0, x1, y1 = stat_panel_region(w, h)
    if x1 <= x0 or y1 <= y0:
        return None
    return read_haste_from_crop(frame_img[y0:y1, x0:x1], ocr=ocr)
