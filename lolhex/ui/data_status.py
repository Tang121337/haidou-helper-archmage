"""数据来源一行字（主窗口和浮窗共用），文字都已转义。"""
from datetime import datetime, timedelta, timezone
from html import escape
import re


def _bjt(value, fmt="%m-%d"):
    try:
        stamp = datetime.fromisoformat(str(value))
        if stamp.tzinfo is not None:
            return stamp.astimezone(timezone(timedelta(hours=8))).strftime(fmt)
    except (TypeError, ValueError):
        pass
    return ""


def _patch_key(value):
    """把 '16.24' 这样的版本号转成可比较的 4 段整数元组；格式不对返回 None。"""
    s = str(value or "").strip()
    if not re.fullmatch(r"\d+(?:\.\d+){1,3}", s):
        return None
    parts = tuple(int(p) for p in s.split("."))
    return parts + (0,) * (4 - len(parts))


def data_status_html(d):
    if not d.get("dataset"):
        parts = ["没有统计数据"]
    else:
        parts = ([d["dataset_mode_label"]] if d.get("dataset_mode_label") else []) + [f"{d.get('dataset_patch')} 版本"]
        matches = d.get("dataset_matches")
        if isinstance(matches, int):
            parts.append(f"{matches / 10000:.0f} 万局")
        day = _bjt(d.get("dataset_snapshot"))
        if day:
            parts.append(f"截至 {day}")
        patch_ver = _patch_key(d.get("patch"))
        dataset_ver = _patch_key(d.get("dataset_patch"))
        if patch_ver is not None and dataset_ver is not None and patch_ver > dataset_ver:
            parts.append(f"游戏已更新到 {d['patch']}，统计数据还没更新")
    if d.get("event_fallback") and d.get("event_label"):
        parts.append(f"{d['event_label']}的数据还没出，先用常规")
    if d.get("error"):
        parts.append("官方资料获取失败")
    return escape(" · ".join(parts))
