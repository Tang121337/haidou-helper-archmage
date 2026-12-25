"""补充数据（海克斯组合与出装流派）读取与渲染测试。"""

import json
import os
from pathlib import Path
import time

from lolhex.data import insights
from lolhex.panel import hero_panel
from lolhex.ui import buildview


class _FakeStore:
    def __init__(self, root: Path):
        self.root = root
        self.static = {"patch": "16.24"}
        self.heroes = {"157": {"id": "157", "name": "亚索", "nick": "疾风剑豪"}}
        self.augments = {
            "1058": {"name": "秘术冲拳", "rarity": "prismatic"},
            "3048": {"name": "弹跳蜜蜂", "rarity": "prismatic"},
        }
        self.items = {
            "123430": {"name": "无尽之刃", "icon": ""},
            "3032": {"name": "育恩塔尔荒野箭", "icon": ""},
            "6333": {"name": "死亡之舞", "icon": ""},
            "3008": {"name": "暴食胫甲", "icon": ""},
            "1018": {"name": "灵巧披风", "icon": ""},
            "3065": {"name": "振奋盔甲", "icon": ""},
        }
        self.ranks = {"heroes": {"157": {"win": 0.59, "games": 100, "pick": 0.05, "rank": 1}}}

    def resolve_hero(self, key):
        return str(key) if str(key) in self.heroes else None

    def hero(self, hid, allow_network=True):
        return {"augments": [], "builds": {}, "skills": [], "spells": {}, "partners": [], "date": "2026-12-23"}

    def win_data(self, hid, allow_network=True):
        return {"label": "统计数据·16.24版本", "patch": "16.24", "sample_win": 0.59, "augments": {}}

    def status(self):
        return {"dataset_revision": "rev1", "official": {}}


class _NoIcons:
    def local(self, kind, item_id, url):
        return None


def _sample_payload(data_date="2026-12-20", win_rate=0.7726):
    return {
        "schema_version": 1,
        "source": "hexvv.cn",
        "patch": "16.24",
        "data_date": data_date,
        "augments": {"9999": {"name": "测试<海克斯>", "rarity": "gold"}},
        "heroes": {
            "157": {
                "name": "亚索",
                "combos": [
                    {"ids": ["1058", "3048"], "win_rate": win_rate},
                    {"ids": ["3048", "9999"], "win_rate": 0.71},
                ],
                "styles": [
                    {
                        "key": "crit",
                        "label": "暴击<测试>",
                        "share": 0.5462,
                        "win_rate": 0.6214,
                        "cores": [
                            {
                                "items": ["123430", "3032", "6333"],
                                "win_rate": 0.6611,
                                "pick_rate": 0.249,
                                "starters": ["1018"],
                                "boots": "3008",
                                "later": ["3065"],
                            }
                        ],
                    }
                ],
            }
        },
    }


def test_missing_and_corrupt_insights_fallback(tmp_path):
    store = _FakeStore(tmp_path)
    p = hero_panel(store, "157")
    assert p["combos"] == [] and p["styles"] == [] and p["insights_revision"] is None

    bad = tmp_path / insights.DEFAULT_FILENAME
    bad.write_text("{not valid json", encoding="utf-8")
    p2 = hero_panel(store, "157")
    assert p2["combos"] == [] and p2["styles"] == [] and p2["insights_revision"] is None

    bad.write_text(json.dumps({"schema_version": 999, "heroes": {}}), encoding="utf-8")
    p3 = hero_panel(store, "157")
    assert p3["combos"] == [] and p3["styles"] == [] and p3["insights_revision"] is None


def test_insights_load_reload_and_render(tmp_path):
    path = tmp_path / insights.DEFAULT_FILENAME
    path.write_text(json.dumps(_sample_payload("2026-12-20", 0.7726), ensure_ascii=False), encoding="utf-8")
    store = _FakeStore(tmp_path)
    p = hero_panel(store, "157")
    assert p["insights_meta"]["data_date"] == "2026-12-20"
    assert len(p["combos"]) == 2
    assert p["combos"][0]["augments"][0]["name"] == "秘术冲拳"
    assert p["combos"][1]["augments"][1]["name"] == "测试<海克斯>"
    assert p["styles"][0]["label"] == "暴击<测试>"

    full_styles = "\n".join(buildview.styles_lines(p, _NoIcons(), show_win=True))
    assert "出装流派" in full_styles and "16.24 · 12-20" in full_styles
    assert "暴击&lt;测试&gt;" in full_styles and "暴击<测试>" not in full_styles
    assert "占比 54.6%" in full_styles and "胜率 62.1%" in full_styles
    assert "无尽之刃" in full_styles and "灵巧披风" in full_styles and "暴食胫甲" in full_styles

    compact_styles = "\n".join(buildview.styles_lines(p, _NoIcons(), show_win=False, compact=True))
    assert "占54.6%" in compact_styles and "66.1%" not in compact_styles

    full_combos = "\n".join(buildview.combos_lines(p, show_win=True))
    assert "海克斯组合" in full_combos and "秘术冲拳 + 弹跳蜜蜂" in full_combos and "77.3%" in full_combos
    assert "测试&lt;海克斯&gt;" in full_combos

    compact_combos = "\n".join(buildview.combos_lines(p, show_win=False, compact=True))
    assert "77.3%" not in compact_combos and "秘术冲拳 + 弹跳蜜蜂" in compact_combos

    # 更新文件后（改变 mtime/内容）revision 变化并读取新数据
    future = time.time() + 5
    path.write_text(json.dumps(_sample_payload("2026-12-21", 0.801), ensure_ascii=False), encoding="utf-8")
    os.utime(path, (future, future))
    p_new = hero_panel(store, "157")
    assert p_new["insights_revision"] != p["insights_revision"]
    assert p_new["combos"][0]["win_rate"] == 0.801
