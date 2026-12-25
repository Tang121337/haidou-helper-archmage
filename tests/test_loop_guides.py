"""英雄套路互刷参考表与选卡提醒测试。"""

import json
from pathlib import Path

from lolhex import recommend
from lolhex.data import loop_guides
from lolhex.panel import hero_panel
from lolhex.ui import buildview


class _FakeStore:
    def __init__(self, root: Path):
        self.root = root
        self.static = {"patch": "16.24"}
        self.heroes = {
            "22": {"id": "22", "name": "艾希", "nick": "寒冰射手"},
            "81": {"id": "81", "name": "伊泽瑞尔", "nick": "探险家"},
            "157": {"id": "157", "name": "亚索", "nick": "疾风剑豪"},
        }
        self.augments = {
            "2087": {"name": "大法师", "rarity": "prismatic"},
            "2018": {"name": "纯粹主义者 - 术师", "rarity": "silver"},
            "2123": {"name": "超负荷", "rarity": "prismatic"},
            "3048": {"name": "弹跳蜜蜂", "rarity": "prismatic"},
        }
        self.items = {}
        self.ranks = {
            "heroes": {"22": {"win": 0.44, "games": 1000, "pick": 0.05, "rank": 170}},
            "augments": {
                "2087": {"win": 0.55, "games": 1000},
                "2018": {"win": 0.52, "games": 1000},
                "2123": {"win": 0.53, "games": 1000},
                "3048": {"win": 0.58, "games": 1000},
            },
        }

    def resolve_hero(self, key):
        return str(key) if str(key) in self.heroes else None

    def hero(self, hid, allow_network=True):
        return {"augments": [], "builds": {}, "skills": [], "spells": {}, "partners": [], "date": "2026-12-23"}

    def win_data(self, hid, allow_network=True):
        return {
            "label": "统计数据·16.24版本",
            "patch": "16.24",
            "sample_win": 0.44,
            "augments": {
                "2087": {"games": 2000, "wins": 1220, "win": 0.61},
                "2018": {"games": 2000, "wins": 970, "win": 0.485},
                "3048": {"games": 2000, "wins": 1000, "win": 0.50},
            },
        }

    def excluded_augments(self):
        return {}

    def status(self):
        return {"dataset_revision": "rev1", "official": {}}


def test_all_table_heroes_present_in_local_dict():
    pub_heroes = Path(r"C:\Users\tangmumu\AppData\Roaming\AramHex\data\public\heroes.json")
    pub_augs = Path(r"C:\Users\tangmumu\AppData\Roaming\AramHex\data\public\augments.json")
    assert len(loop_guides.HERO_LOOP_GUIDES) == 40
    if pub_heroes.is_file():
        heroes = json.loads(pub_heroes.read_text(encoding="utf-8"))
        assert set(loop_guides.HERO_LOOP_GUIDES) <= set(heroes)
    if pub_augs.is_file():
        augs = json.loads(pub_augs.read_text(encoding="utf-8"))
        assert set(loop_guides.LOOP_AUGMENTS) <= set(augs)


def test_bv1rxulznend_entries_loaded():
    expected = {
        "245": ("W/R", 300, 300),
        "60": ("W/E", 234, 150),
        "876": ("W/E", 234, 150),
        "21": ("W/E", 242, 155),
        "42": ("W/E", 193, 127),
        "102": ("W/E", 186, 123),
        "901": ("W/E", 241, 155),
        "950": ("Q/E", 100, 67),
        "143": ("W/E", 200, 131),
        "121": ("W/E", 275, 173),
        "18": ("Q/W", 202, 132),
        "72": ("W/Q", 176, 117),
    }
    for hid, (route, target, pure) in expected.items():
        g = loop_guides.get_guide(hid)
        assert g is not None, hid
        assert g["route"] == route, hid
        assert g["target_haste"] == target, hid
        assert g["pure_haste"] == pure, hid
    assert loop_guides.get_guide("904")["target_haste"] == 170


def test_evaluate_triggers_loop_tip_only_on_matching_hero_and_augment(tmp_path):
    store = _FakeStore(tmp_path)

    ev_hit = recommend.evaluate(store, "22", ["2087", "2018", "3048"])
    assert ev_hit["loop_tip"] is not None
    assert ev_hit["loop_tip"]["route"] == "E/R"
    assert ev_hit["loop_tip"]["triggers"] == ["大法师", "纯粹主义者 - 术师"]
    assert ev_hit["slots"][0]["loop_tip"]["augment_id"] == "2087"
    assert ev_hit["slots"][1]["loop_tip"]["augment_id"] == "2018"
    assert "loop_tip" not in ev_hit["slots"][2]
    banner = loop_guides.format_offer_banner(ev_hit["loop_tip"], html_out=True)
    assert "无限水晶箭" in banner and "196~230" in banner and "纯粹约 135" in banner

    ev_no_aug = recommend.evaluate(store, "22", ["3048"])
    assert ev_no_aug["loop_tip"] is None
    assert "loop_tip" not in ev_no_aug["slots"][0]

    ev_other_hero = recommend.evaluate(store, "157", ["2087", "2018", "2123"])
    assert ev_other_hero["loop_tip"] is None
    assert all("loop_tip" not in s for s in ev_other_hero["slots"])


def test_panel_and_buildview_render_loop_guide(tmp_path):
    store = _FakeStore(tmp_path)
    p = hero_panel(store, "81")
    assert p["loop_guide"]["route"] == "W/E 或 E/R"
    full = "\n".join(buildview.loop_guide_lines(p))
    assert "互刷参考" in full and "居家办公" in full and "约 450" in full and "约 400" in full
    compact = "\n".join(buildview.loop_guide_lines(p, compact=True))
    assert "互刷参考" in compact and "W/E 或 E/R" in compact

    p_none = hero_panel(store, "157")
    assert p_none["loop_guide"] is None
    assert buildview.loop_guide_lines(p_none) == []
