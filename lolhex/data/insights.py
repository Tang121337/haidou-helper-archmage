"""可选的本地补充数据读取（海克斯组合与出装流派）。

数据保存在 <store.root>/extra_insights.json，与 AramHex 主数据目录 data/public/ 完全隔离：
- 不参与 data/public/ 的 SHA-256 清单校验；
- 不受每 6 小时自动同步覆盖；
- 文件缺失、损坏或格式不对时静默退回空数据，不影响助手正常运行。
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
import threading

log = logging.getLogger(__name__)

DEFAULT_FILENAME = "extra_insights.json"
SCHEMA_VERSION = 1

_CACHE_LOCK = threading.Lock()
_STORES: dict[Path, "InsightsStore"] = {}


def _valid_rate(value) -> float | None:
    if type(value) in (int, float) and 0.0 <= float(value) <= 1.0:
        return float(value)
    return None


def _id_str(value) -> str | None:
    s = str(value) if value is not None else ""
    return s if s.isascii() and s.isdigit() and len(s) <= 8 else None


def _id_list(values) -> list[str]:
    if not isinstance(values, list):
        return []
    out: list[str] = []
    for v in values:
        s = _id_str(v)
        if s is not None:
            out.append(s)
    return out


class InsightsStore:
    """按文件 mtime/size 缓存的只读补充数据。"""

    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = threading.Lock()
        self._stamp: tuple[int, int] | None = None
        self._revision: str | None = None
        self._meta: dict = {}
        self._augments: dict[str, dict] = {}
        self._heroes: dict[str, dict] = {}

    def _reload_if_needed(self) -> None:
        try:
            st = self.path.stat()
            stamp: tuple[int, int] | None = (st.st_mtime_ns, st.st_size)
        except OSError:
            stamp = None

        if stamp == self._stamp:
            return

        self._stamp = stamp
        if stamp is None:
            self._revision = None
            self._meta = {}
            self._augments = {}
            self._heroes = {}
            return

        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            log.warning("补充数据 %s 读取失败，已忽略：%s", self.path, exc)
            self._revision = None
            self._meta = {}
            self._augments = {}
            self._heroes = {}
            return

        if (not isinstance(raw, dict)
                or raw.get("schema_version") != SCHEMA_VERSION
                or not isinstance(raw.get("heroes"), dict)):
            log.warning("补充数据 %s 格式不支持，已忽略", self.path)
            self._revision = None
            self._meta = {}
            self._augments = {}
            self._heroes = {}
            return

        patch = str(raw.get("patch") or "").strip()
        data_date = str(raw.get("data_date") or "").strip()
        source = str(raw.get("source") or "").strip()
        self._meta = {"source": source, "patch": patch, "data_date": data_date}
        self._augments = raw.get("augments") if isinstance(raw.get("augments"), dict) else {}
        self._heroes = raw["heroes"]
        self._revision = f"{patch}:{data_date}:{stamp[0]}:{stamp[1]}"

    def revision(self) -> str | None:
        with self._lock:
            self._reload_if_needed()
            return self._revision

    def meta(self) -> dict | None:
        with self._lock:
            self._reload_if_needed()
            return dict(self._meta) if self._revision else None

    def hero(self, hero_id: str) -> dict | None:
        """返回规范化后的单英雄补充数据 {combos, styles, augments_meta, meta}；没有返回 None。"""
        with self._lock:
            self._reload_if_needed()
            if not self._revision:
                return None
            raw = self._heroes.get(str(hero_id))
            if not isinstance(raw, dict):
                return None

            combos: list[dict] = []
            for cb in raw.get("combos") or []:
                if not isinstance(cb, dict):
                    continue
                ids = _id_list(cb.get("ids"))
                wr = _valid_rate(cb.get("win_rate"))
                if len(ids) >= 2 and wr is not None:
                    combos.append({"ids": ids[:2], "win_rate": wr})
            combos.sort(key=lambda x: -x["win_rate"])

            styles: list[dict] = []
            for st_obj in raw.get("styles") or []:
                if not isinstance(st_obj, dict):
                    continue
                label = str(st_obj.get("label") or "").strip()
                if not label:
                    continue
                cores: list[dict] = []
                for core in st_obj.get("cores") or []:
                    if not isinstance(core, dict):
                        continue
                    items = _id_list(core.get("items"))
                    if len(items) < 2:
                        continue
                    cores.append({
                        "items": items[:3],
                        "win_rate": _valid_rate(core.get("win_rate")),
                        "pick_rate": _valid_rate(core.get("pick_rate")),
                        "starters": _id_list(core.get("starters"))[:4],
                        "boots": _id_str(core.get("boots")),
                        "later": _id_list(core.get("later"))[:6],
                    })
                if not cores:
                    continue
                styles.append({
                    "key": str(st_obj.get("key") or label),
                    "label": label,
                    "share": _valid_rate(st_obj.get("share")),
                    "win_rate": _valid_rate(st_obj.get("win_rate")),
                    "cores": cores[:3],
                })

            if not combos and not styles:
                return None
            return {
                "combos": combos[:8],
                "styles": styles[:4],
                "augments_meta": self._augments,
                "meta": dict(self._meta),
            }


def for_store(store) -> InsightsStore | None:
    root = getattr(store, "root", None)
    if not isinstance(root, (str, Path)):
        return None
    path = (Path(root) / DEFAULT_FILENAME).resolve()
    with _CACHE_LOCK:
        inst = _STORES.get(path)
        if inst is None:
            inst = InsightsStore(path)
            _STORES[path] = inst
        return inst


def revision_for_store(store) -> str | None:
    inst = for_store(store)
    return inst.revision() if inst is not None else None
