"""大法师模块（海斗 4.0 · 47 套互刷总表）、独立分栏与选卡提醒测试。"""

import json
from pathlib import Path

from lolhex import recommend
from lolhex.data import loop_guides
from lolhex.panel import hero_panel
from lolhex.ui import buildview

_BUNDLED = Path(__file__).resolve().parent.parent / "lolhex" / "data" / "bundled"


class _FakeStore:
    def __init__(self, root: Path):
        self.root = root
        self.static = {"patch": "16.24"}
        self.heroes = {
            "1": {"id": "1", "name": "安妮", "nick": "黑暗之女"},
            "22": {"id": "22", "name": "艾希", "nick": "寒冰射手"},
            "53": {"id": "53", "name": "布里茨", "nick": "蒸汽机器人"},
            "81": {"id": "81", "name": "伊泽瑞尔", "nick": "探险家"},
            "106": {"id": "106", "name": "沃利贝尔", "nick": "不灭狂雷"},
            "157": {"id": "157", "name": "亚索", "nick": "疾风剑豪"},
            "245": {"id": "245", "name": "艾克", "nick": "时间刺客"},
        }
        self.augments = {
            "2087": {"name": "大法师", "rarity": "prismatic"},
            "2018": {"name": "纯粹主义者 - 术师", "rarity": "silver"},
            "2123": {"name": "超负荷", "rarity": "prismatic"},
            "3048": {"name": "弹跳蜜蜂", "rarity": "prismatic"},
        }
        meta_path = _BUNDLED / "item_metadata.json"
        if meta_path.is_file():
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            self.items = {k: {"name": v.get("name", k), "icon": ""} for k, v in meta.items()}
        else:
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

    def hero_terms(self, hid):
        return []

    def hero(self, hid, allow_network=True):
        return {"augments": [], "builds": {}, "skills": [], "spells": {}, "partners": [], "date": "2026-12-28"}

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


class _NoIcons:
    def local(self, kind, item_id, url):
        return None


def test_all_47_sets_ids_and_shape_valid():
    assert len(loop_guides.HERO_LOOP_SETS) == 46
    assert loop_guides.TOTAL_SETS == 47

    heroes = json.loads((_BUNDLED / "heroes.json").read_text(encoding="utf-8"))
    items = json.loads((_BUNDLED / "item_metadata.json").read_text(encoding="utf-8"))
    augs = json.loads((_BUNDLED / "augments.json").read_text(encoding="utf-8"))

    assert set(loop_guides.HERO_LOOP_SETS) <= set(heroes)
    assert set(loop_guides.LOOP_AUGMENTS) <= set(augs)

    unplayable_solo = {"245", "888", "81"}
    for hid, sets in loop_guides.HERO_LOOP_SETS.items():
        assert sets, f"empty sets for {hid}"
        for st in sets:
            assert len(st["pure_items"]) == 6, f"pure_items len != 6 for {hid}"
            for iid in st["pure_items"]:
                assert iid in items, f"missing pure item {iid} for hero {hid}"
            if hid in unplayable_solo:
                assert st["solo_haste"] is None
                assert st["solo_items"] == []
                assert "刷不动" in st["solo_note"]
            else:
                assert isinstance(st["solo_haste"], int)
                assert len(st["solo_items"]) == 6, f"solo_items len != 6 for {hid}"
                for iid in st["solo_items"]:
                    assert iid in items, f"missing solo item {iid} for hero {hid}"

    for hid in unplayable_solo:
        assert loop_guides.get_guide(hid)["requires_pure"] is True

    # 机器人（53）有两套方案
    blitz_sets = loop_guides.get_sets("53")
    assert len(blitz_sets) == 2
    assert (blitz_sets[0]["route"], blitz_sets[0]["solo_haste"], blitz_sets[0]["pure_haste"]) == ("Q/W", 220, 143)
    assert (blitz_sets[1]["route"], blitz_sets[1]["solo_haste"], blitz_sets[1]["pure_haste"]) == ("W/R", 300, 186)


def test_chart_spot_checks():
    cases = {
        "22": ("E/R", "E 2级、R 2级", 207, 135, False),
        "26": ("Q/W", "Q 1级、W 点满", 72, 47, False),
        "34": ("Q/W", "Q 1级、W 点满", 140, 94, False),
        "800": ("Q/E", "Q 2级、E 点满", 182, 120, False),
        "17": ("W/R", "W 点满、R 点满", 427, 246, False),
        "245": ("W/R", "W 1级、R 点满", 297, 297, True),
        "81": ("E/R", "E 1级、R 点满", 421, 421, True),
        "89": ("Q/E", "Q 点满、E 点满", 200, 131, False),
        "131": ("Q/W", "Q 1级、W 点满", 211, 138, False),
    }
    for hid, (route, skill_tip, target, pure, req_pure) in cases.items():
        g = loop_guides.get_guide(hid)
        assert g is not None, hid
        assert g["route"] == route, hid
        assert g["skill_tip"] == skill_tip, hid
        assert g["target_haste"] == target, hid
        assert g["pure_haste"] == pure, hid
        assert g["requires_pure"] is req_pure, hid

    # 凛冬之临统一为 3119（非末日寒冬 3121）
    for hid in ("121", "98", "111", "89"):
        st = loop_guides.get_sets(hid)[0]
        assert "3119" in st["solo_items"] and "3119" in st["pure_items"], hid
        assert "3121" not in st["solo_items"] and "3121" not in st["pure_items"], hid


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
    assert "E ⇄ R 互刷" in banner and "207" in banner and "135" in banner

    ev_no_aug = recommend.evaluate(store, "22", ["3048"])
    assert ev_no_aug["loop_tip"] is None
    assert "loop_tip" not in ev_no_aug["slots"][0]

    ev_other_hero = recommend.evaluate(store, "157", ["2087", "2018", "2123"])
    assert ev_other_hero["loop_tip"] is None
    assert all("loop_tip" not in s for s in ev_other_hero["slots"])


def test_panel_and_buildview_render_archmage_module(tmp_path):
    store = _FakeStore(tmp_path)
    p = hero_panel(store, "81")
    assert p["loop_guide"]["route"] == "E/R"
    assert p["loop_guide"]["requires_pure"] is True
    full = "\n".join(buildview.archmage_lines(p, _NoIcons()))
    assert buildview.ARCHMAGE_TITLE in full
    assert "刷不动" in full and "421" in full and "魔宗" in full and "大天使之杖" in full
    compact = "\n".join(buildview.archmage_lines(p, _NoIcons(), size=20, compact=True, include_header=False))
    assert "大法师+术师 421" in compact and "刷不动" in compact

    p_ashe = hero_panel(store, "22")
    full_ashe = "\n".join(buildview.loop_guide_lines(p_ashe, _NoIcons()))
    assert "只有大法师" in full_ashe and "207" in full_ashe and "帝国指令" in full_ashe
    assert "大法师 + 术师" in full_ashe and "135" in full_ashe and "纳什之牙" in full_ashe

    p_none = hero_panel(store, "157")
    assert p_none["loop_guide"] is None
    assert buildview.archmage_lines(p_none, _NoIcons()) == []
    assert buildview.loop_guide_lines(p_none) == []


def test_mainwindow_separates_archmage_tab(tmp_path, monkeypatch):
    import os
    import pytest
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtCore import QTimer
    from lolhex.config import Settings
    from lolhex.engine import Engine
    from lolhex.ui import theme
    from lolhex.ui.mainwindow import MainWindow
    from lolhex.ui.overlay import Overlay

    monkeypatch.setenv("ARAMHEX_HOME", str(tmp_path))
    monkeypatch.setattr(Engine, "_prefetch_hero", lambda *a: None)
    monkeypatch.setattr(QtWidgets.QMessageBox, "information", staticmethod(lambda *a, **k: None))
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    old = app.style().objectName(), app.palette(), app.styleSheet()
    theme.apply(app)
    settings = Settings.load()
    settings.seen_welcome = True
    engine = Engine(settings, home=tmp_path, store=_FakeStore(tmp_path))
    monkeypatch.setattr(engine.icons, "local", lambda *a: None)
    overlay = Overlay(engine)
    window = MainWindow(engine, overlay)
    overlay.timer.stop()
    for timer in window.findChildren(QTimer):
        timer.stop()
    try:
        titles = [window.tabs.tabText(i) for i in range(window.tabs.count())]
        assert titles == ["出装与加点", "以小东装备推荐", "大法师模块", "海克斯选择", "设置"]

        # 互刷进度条控件位于「大法师模块」页，而非「设置」页
        am_page = window.tabs.widget(2)
        settings_page = window.tabs.widget(4)
        assert am_page.isAncestorOf(window.set_loop_lock)
        assert am_page.isAncestorOf(window.btn_loop_reset)
        assert am_page.isAncestorOf(window.set_loop_opacity)
        assert not settings_page.isAncestorOf(window.set_loop_lock)

        # 锁定开关可正常写入设置
        window.set_loop_lock.setChecked(True)
        assert engine.settings.loop_hud_locked is True

        window.show()
        window.refresh()
        assert "还没有选英雄" in window.tab_archmage.text()

        # 选中艾希（22）：独立页显示双套出装与加点，常规页不混入大法师内容
        engine.set_hero("22")
        window.refresh()
        am_html = window.tab_archmage.text()
        hero_html = window.tab_hero.text()
        assert "大法师模块" in am_html and "207" in am_html and "135" in am_html
        assert "E 2级、R 2级" in am_html and "帝国指令" in am_html and "巫妖之祸" in am_html
        assert "大法师模块" not in hero_html and "互刷参考" not in hero_html and "E 2级、R 2级" not in hero_html

        # 选中机器人（53）：展示两套方案
        engine.set_hero("53")
        window.refresh()
        blitz_html = window.tab_archmage.text()
        assert "方案 1" in blitz_html and "方案 2" in blitz_html
        assert "220" in blitz_html and "300" in blitz_html

        # 选中 EZ（81）：显示刷不动提示与 421 套出装
        engine.set_hero("81")
        window.refresh()
        ez_html = window.tab_archmage.text()
        assert "刷不动" in ez_html and "421" in ez_html

        # 切换到非大法师英雄（1）：显示暂无提示
        engine.set_hero("1")
        window.refresh()
        assert "暂无" in window.tab_archmage.text() and "47 套" in window.tab_archmage.text()

        # 超长内容仅在自身滚动区滚动，不影响设置页「检查更新」可见
        window.resize(700, 526)
        window.tabs.setCurrentIndex(2)
        window.tab_archmage.setText("<br>".join(["大法师模块"] * 100))
        for _ in range(5):
            app.processEvents()
        scroll = am_page.findChild(QtWidgets.QScrollArea)
        assert scroll.verticalScrollBar().maximum() > 0
        assert window.centralWidget().verticalScrollBar().maximum() == 0
        window.tabs.setCurrentIndex(4)
        for _ in range(5):
            app.processEvents()
        assert window.btn_check.isVisible()
        rect = window.btn_check.rect()
        node = window.btn_check
        while node.parentWidget():
            rect.translate(node.pos())
            node = node.parentWidget()
            assert node.rect().contains(rect)
    finally:
        window.hide()
        overlay.set_visible(False)
        window.deleteLater()
        overlay.panel.deleteLater()
        overlay.badges.deleteLater()
        overlay.champ.deleteLater()
        engine.stop()
        if hasattr(app, "_zh"):
            app.removeTranslator(app._zh)
        app.setStyleSheet(old[2])
        app.setStyle(QtWidgets.QStyleFactory.create(old[0]) or "Fusion")
        app.setPalette(old[1])
        app.processEvents()


def test_overlay_separates_archmage_tab(tmp_path, monkeypatch):
    import os
    import pytest
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    from lolhex.config import Settings
    from lolhex.engine import Engine
    from lolhex.ui.overlay import BadgeLayer, ControlPanel

    monkeypatch.setattr(Engine, "_prefetch_hero", lambda *a: None)
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    store = _FakeStore(tmp_path)
    store.hero = lambda hid, allow_network=True: {
        "augments": [],
        "builds": {
            "core": [
                {"items": [{"id": "4005", "name": "帝国指令", "icon": ""}], "win": 0.55, "ordered": True}
            ]
        },
        "skills": [],
        "spells": {},
        "partners": [],
        "date": "2026-12-28",
    }
    engine = Engine(Settings(), home=tmp_path, store=store)
    monkeypatch.setattr(engine.icons, "local", lambda *a: None)
    panel = ControlPanel(engine)
    monkeypatch.setattr(panel, "_place_body", lambda: None)
    monkeypatch.setattr(panel, "give_back_focus", lambda: None)
    try:
        panel.expanded = True
        # 布里茨（53）：仅大法师（无以小东）
        engine.set_hero("53")
        panel.update_from(engine.snapshot())
        assert not panel.tab_bar.isHidden()
        assert panel.btn_tab_yxd.isHidden()
        assert not panel.btn_tab_archmage.isHidden()
        assert not panel.loop_lock_btn.isHidden()

        # 艾希（22）：同时有以小东与大法师
        engine.set_hero("22")
        panel.update_from(engine.snapshot())
        assert not panel.tab_bar.isHidden()
        assert not panel.btn_tab_yxd.isHidden()
        assert not panel.btn_tab_archmage.isHidden()
        assert not panel.loop_lock_btn.isHidden()
        assert "核心三件" in panel.info.text()
        assert "互刷参考" not in panel.info.text() and "E 2级、R 2级" not in panel.info.text()

        # 游戏内浮窗不再弹出「互刷提醒」，卡片标签层也不绘制互刷提醒框
        assert not hasattr(BadgeLayer, "_paint_loop_tip")
        snap = engine.snapshot()
        snap["evaluation"] = {
            "advice": "首选大法师",
            "slots": [],
            "loop_tip": loop_guides.build_offer_tip("22", ["2087"]),
        }
        panel.update_from(snap)
        assert "互刷提醒" not in panel.info.text()

        # 切换到「大法师模块」视图
        panel.btn_tab_archmage.click()
        am_info = panel.info.text()
        assert "E 2级、R 2级" in am_info and "单大法师 207" in am_info and "大法师+术师 135" in am_info
        assert "核心三件" not in am_info

        # 切换到无以小东且无大法师的英雄（1）：隐藏切换栏并复位为常规推荐
        engine.set_hero("1")
        panel.update_from(engine.snapshot())
        assert panel.tab_bar.isHidden()
        assert panel.loop_lock_btn.isHidden()
        assert panel._build_tab == "standard"
    finally:
        panel.close()
        panel.body_win.close()
        engine.stop()
        app.processEvents()
