"""自定义英雄配装模块测试（涵盖全部 61 位英雄）。"""

import json
from pathlib import Path

from lolhex.data import custom_builds
from lolhex.panel import hero_panel
from lolhex.ui import buildview


class _FakeStore:
    def __init__(self, root: Path):
        self.root = root
        self.static = {"patch": "16.24"}
        self.heroes = {
            "1": {"id": "1", "name": "安妮", "nick": "黑暗之女"},
            "106": {"id": "106", "name": "沃利贝尔", "nick": "不灭狂雷"},
            "904": {"id": "904", "name": "亚恒", "nick": "不落魔锋"},
        }
        self.augments = {
            "1349": {"name": "终极唤醒"},
            "1006": {"name": "利刃华尔兹"},
            "1058": {"name": "秘术冲拳"},
            "1013": {"name": "星界躯体"},
            "1068": {"name": "循环往复"},
            "2083": {"name": "牙仙子"},
            "1022": {"name": "灵巧"},
            "1138": {"name": "渴血"},
            "1205": {"name": "物理转魔法"},
            "3048": {"name": "弹跳蜜蜂"},
            "1053": {"name": "科学狂人"},
            "1195": {"name": "巨人杀手"},
            "1029": {"name": "虚幻武器"},
            "1071": {"name": "更万用的瞄准镜"},
            "1007": {"name": "大力"},
            "1206": {"name": "魔法转物理"},
            "2009": {"name": "狂热者"},
        }
        self.items = {
            "3177": {"name": "守护者之刃", "icon": ""},
            "1052": {"name": "增幅典籍", "icon": ""},
            "3087": {"name": "斯塔缇克电刃", "icon": ""},
            "2510": {"name": "黄昏与黎明", "icon": ""},
            "3302": {"name": "界弓", "icon": ""},
            "3008": {"name": "暴食胫甲", "icon": ""},
            "3143": {"name": "兰顿之兆", "icon": ""},
            "3065": {"name": "振奋盔甲", "icon": ""},
            "4633": {"name": "裂隙制造者", "icon": ""},
            "6333": {"name": "死亡之舞", "icon": ""},
            "6665": {"name": "千变者贾修", "icon": ""},
            "1036": {"name": "长剑", "icon": ""},
            "6631": {"name": "挺进破坏者", "icon": ""},
            "6696": {"name": "公理圆弧", "icon": ""},
            "126697": {"name": "狂妄", "icon": ""},
            "2517": {"name": "无穷饥渴", "icon": ""},
            "3036": {"name": "多米尼克领主的致意", "icon": ""},
            "3111": {"name": "水银之靴", "icon": ""},
            "2501": {"name": "霸王血铠", "icon": ""},
            "3139": {"name": "水银弯刀", "icon": ""},
            "2504": {"name": "败魔", "icon": ""},
            "3031": {"name": "无尽之刃", "icon": ""},
        }
        self.ranks = {"heroes": {}}

    def resolve_hero(self, key):
        return str(key) if str(key) in self.heroes else None

    def hero_terms(self, hid):
        return []

    def hero(self, hid, allow_network=True):
        return {"augments": [], "builds": {}, "skills": [], "spells": {}, "partners": [], "date": "2026-12-24"}

    def win_data(self, hid, allow_network=True):
        return {"label": "统计数据·16.24版本", "patch": "16.24", "sample_win": 0.5, "augments": {}}

    def status(self):
        return {"dataset_revision": "rev1", "official": {}}


class _NoIcons:
    def local(self, kind, item_id, url):
        return None


def test_all_custom_builds_ids_valid():
    assert len(custom_builds.CUSTOM_BUILDS) == 61
    pub = Path(r"C:\Users\tangmumu\AppData\Roaming\AramHex\data\public")
    if (pub / "heroes.json").is_file():
        heroes = json.loads((pub / "heroes.json").read_text(encoding="utf-8"))
        assert set(custom_builds.CUSTOM_BUILDS) <= set(heroes)
    if (pub / "item_metadata.json").is_file():
        meta = json.loads((pub / "item_metadata.json").read_text(encoding="utf-8"))
        for hid, cbs in custom_builds.CUSTOM_BUILDS.items():
            for cb in cbs:
                for _, iids, _ in cb["rows"]:
                    assert iids, f"empty row for {hid}"
                    for iid in iids:
                        assert iid in meta, f"missing item {iid} for hero {hid}"
    if (pub / "augments.json").is_file():
        augs = json.loads((pub / "augments.json").read_text(encoding="utf-8"))
        for hid, cbs in custom_builds.CUSTOM_BUILDS.items():
            for cb in cbs:
                for aid in cb.get("augments") or []:
                    assert aid in augs, f"missing augment {aid} for hero {hid}"


def test_volibear_custom_build_and_render(tmp_path):
    voli = custom_builds.get_builds("106")
    assert len(voli) == 1
    assert voli[0]["skill_order"] == "主 W 副 Q"
    assert voli[0]["rows"] == [
        ("出门装", ["3177", "1052"], " + "),
        ("前四件顺序", ["3087", "2510", "3302", "3008"], " → "),
        ("第五件四选一", ["3143", "3065", "4633", "6333"], " / "),
        ("最后一件", ["6665"], ""),
    ]

    store = _FakeStore(tmp_path)
    p = hero_panel(store, "106")
    assert len(p["custom_builds"]) == 1
    full = "\n".join(buildview.custom_builds_lines(p, _NoIcons()))
    assert buildview.YIXIAODONG_TITLE in full
    assert "以小冬 · " not in full
    assert "第47期（电刀黄昏流）" in full
    for name in ("出门装", "守护者之刃", "增幅典籍", "前四件顺序", "斯塔缇克电刃",
                 "黄昏与黎明", "界弓", "暴食胫甲", "第五件四选一", "兰顿之兆",
                 "振奋盔甲", "裂隙制造者", "死亡之舞", "最后一件", "千变者贾修",
                 "加点", "主 W 副 Q", "推荐海克斯", "终极唤醒", "秘术冲拳"):
        assert name in full

    compact = "\n".join(buildview.custom_builds_lines(p, _NoIcons(), size=20, compact=True))
    assert "加点 主 W 副 Q" in compact and "前四件顺序" in compact and "千变者贾修" in compact
    assert "推荐海克斯" not in compact

    compact_with_augs = "\n".join(
        buildview.custom_builds_lines(p, _NoIcons(), size=20, compact=True, include_header=False, show_augments=True)
    )
    assert buildview.YIXIAODONG_TITLE not in compact_with_augs
    assert "第47期（电刀黄昏流）" in compact_with_augs
    assert "推荐海克斯" in compact_with_augs and "终极唤醒" in compact_with_augs

    # 未收录英雄返回空
    p_other = hero_panel(store, "1")
    assert p_other["custom_builds"] == []
    assert buildview.custom_builds_lines(p_other, _NoIcons()) == []


def test_zaahen_custom_build_and_render(tmp_path):
    zaahen = custom_builds.get_builds("904")
    assert len(zaahen) == 1
    assert zaahen[0]["label"] == "以小冬 · 第57期（公式战士流）"
    assert zaahen[0]["skill_order"] == ""
    assert zaahen[0]["rows"] == [
        ("出门装", ["3177", "1036"], " + "),
        ("第一件（首选挺进）", ["6631", "6696", "126697"], " / "),
        ("后续核心", ["6333", "2517", "3036"], " → "),
        ("鞋子二选一（饥渴后）", ["3008", "3111"], " / "),
        ("最后一件（首选血铠/容错）", ["2501", "3143", "3139", "2504"], " / "),
        ("有暴击海克斯可选", ["3031"], ""),
    ]
    assert zaahen[0]["augments"] == ["3048", "1053", "1195", "2083", "1029", "1071", "1007", "1206", "2009"]

    store = _FakeStore(tmp_path)
    p = hero_panel(store, "904")
    assert len(p["custom_builds"]) == 1
    full = "\n".join(buildview.custom_builds_lines(p, _NoIcons()))
    for name in ("守护者之刃", "挺进破坏者", "公理圆弧", "狂妄", "死亡之舞",
                 "无穷饥渴", "多米尼克领主的致意", "暴食胫甲", "水银之靴",
                 "霸王血铠", "兰顿之兆", "水银弯刀", "败魔", "无尽之刃",
                 "推荐海克斯", "弹跳蜜蜂", "科学狂人", "巨人杀手", "牙仙子",
                 "虚幻武器", "更万用的瞄准镜", "大力", "魔法转物理", "狂热者"):
        assert name in full

    compact = "\n".join(buildview.custom_builds_lines(p, _NoIcons(), size=20, compact=True))
    assert "以小东装备推荐" in compact and "第57期（公式战士流）" in compact and "挺进破坏者" in compact and "霸王血铠" in compact
    assert "推荐海克斯" not in compact


def test_latest_yxd_episodes_ep58_ep59_ep25():
    asol = custom_builds.get_builds("136")
    assert [cb["label"] for cb in asol] == [
        "以小冬 · 第58期（常规半肉流）",
        "以小冬 · 第58期（低压清线流）",
    ]
    assert asol[0]["rows"][1] == ("前三件固定", ["3116", "6653", "8010"], " → ")

    skarner = custom_builds.get_builds("72")
    assert len(skarner) == 1
    assert skarner[0]["label"] == "以小冬 · 第59期（面具半肉公式流）"
    assert skarner[0]["rows"][0] == ("出门装（常规/无CD卡）", ["3177", "1052"], " + ")
    assert skarner[0]["augments"] == ["2123", "1004", "1388", "1013", "1029", "3088"]

    lillia = custom_builds.get_builds("876")
    assert len(lillia) == 1
    assert lillia[0]["label"] == "以小冬 · 第25期（面具放血发育流）"
    assert lillia[0]["rows"][1] == ("核心（鞋按阵容）", ["6653", "8010"], " → ")

    shyvana = custom_builds.get_builds("102")
    assert len(shyvana) == 1
    assert shyvana[0]["label"] == "以小冬 · 异食癖第2期（AP喷火流）"
    assert shyvana[0]["rows"][0] == ("出门装（勿省守护者）", ["3177", "1052"], " + ")
    assert shyvana[0]["rows"][1] == ("前三件固定", ["6653", "4645", "2510"], " → ")
    assert shyvana[0]["augments"] == ["1349", "2123", "1388", "1029", "1068", "2100", "3055", "1333", "3121"]


def test_remaining_11_episodes_loaded():
    for hid in ("22", "39", "81", "96", "103", "121", "142", "164", "235", "517", "804"):
        assert custom_builds.get_builds(hid), f"missing {hid}"
    assert custom_builds.get_builds("121")[1]["rows"][1][1][1] == "6699"  # 电震涡流剑（三轮刃）
    assert custom_builds.get_builds("81")[0]["rows"][2][1] == ["3036", "6694"]  # 赛瑞尔达的怨恨（冰刀）
    assert custom_builds.get_builds("517")[0]["rows"][1][1] == ["3508", "123430", "6333"]  # 毁坏仪式（盾书）


def test_custom_builds_html_escaping():
    d = {
        "custom_builds": [{
            "label": "流派<1>",
            "skill_order": "主<Q>副E",
            "rows": [{"title": "出门<装>", "items": [{"id": "1", "name": "铁剑", "icon": ""}], "sep": " & "}],
            "augments": [{"id": "1", "name": "强化<A>"}],
        }]
    }
    full = "\n".join(buildview.custom_builds_lines(d, _NoIcons()))
    assert "流派&lt;1&gt;" in full and "主&lt;Q&gt;副E" in full
    assert "出门&lt;装&gt;" in full and "强化&lt;A&gt;" in full
    assert "<1>" not in full and "<Q>" not in full


def test_mainwindow_separates_yxd_tab(tmp_path, monkeypatch):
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

        # 未选英雄时两个标签页均提示未选英雄
        window.show()
        window.refresh()
        assert "还没有选英雄" in window.tab_hero.text()
        assert "还没有选英雄" in window.tab_yxd.text()

        # 选中狗熊（106）：独立页显示以小东配装，常规页不混入
        engine.set_hero("106")
        window.refresh()
        yxd_html = window.tab_yxd.text()
        hero_html = window.tab_hero.text()
        assert "以小东装备推荐" in yxd_html
        assert "第47期（电刀黄昏流）" in yxd_html
        assert "斯塔缇克电刃" in yxd_html and "黄昏与黎明" in yxd_html and "主 W 副 Q" in yxd_html
        assert "第47期（电刀黄昏流）" not in hero_html
        assert "以小东装备推荐" not in hero_html

        # 切换到未收录英雄（1）：显示暂无提示
        engine.set_hero("1")
        window.refresh()
        assert "暂无" in window.tab_yxd.text() and "以小东装备推荐" in window.tab_yxd.text()

        # 超长内容仅在自身滚动区滚动，不影响设置页「检查更新」可见
        window.resize(700, 526)
        window.tabs.setCurrentIndex(1)
        window.tab_yxd.setText("<br>".join(["以小东装备推荐"] * 100))
        for _ in range(5):
            app.processEvents()
        assert window.tabs.widget(1).verticalScrollBar().maximum() > 0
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


def test_overlay_separates_yxd_tab(tmp_path, monkeypatch):
    import os
    import pytest
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    from lolhex.config import Settings
    from lolhex.engine import Engine
    from lolhex.ui.overlay import ControlPanel

    monkeypatch.setattr(Engine, "_prefetch_hero", lambda *a: None)
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    store = _FakeStore(tmp_path)
    store.hero = lambda hid, allow_network=True: {
        "augments": [],
        "builds": {
            "core": [
                {"items": [{"id": "3087", "name": "斯塔缇克电刃", "icon": ""}], "win": 0.55, "ordered": True}
            ]
        },
        "skills": [],
        "spells": {},
        "partners": [],
        "date": "2026-12-24",
    }
    engine = Engine(Settings(), home=tmp_path, store=store)
    monkeypatch.setattr(engine.icons, "local", lambda *a: None)
    panel = ControlPanel(engine)
    monkeypatch.setattr(panel, "_place_body", lambda: None)
    monkeypatch.setattr(panel, "give_back_focus", lambda: None)
    try:
        panel.expanded = True
        engine.set_hero("106")
        panel.update_from(engine.snapshot())
        assert not panel.tab_bar.isHidden()
        assert "核心三件" in panel.info.text()
        assert "第47期（电刀黄昏流）" not in panel.info.text()

        # 切换到「以小东装备推荐」视图
        panel.btn_tab_yxd.click()
        yxd_info = panel.info.text()
        assert "第47期（电刀黄昏流）" in yxd_info
        assert "推荐海克斯" in yxd_info and "终极唤醒" in yxd_info
        assert "核心三件" not in yxd_info and "出装流派" not in yxd_info

        # 切回未收录英雄：切换栏自动隐藏并回到常规视图
        engine.set_hero("1")
        panel.update_from(engine.snapshot())
        assert panel.tab_bar.isHidden()
        assert panel._build_tab == "standard"
    finally:
        panel.close()
        panel.body_win.close()
        engine.stop()
        app.processEvents()
