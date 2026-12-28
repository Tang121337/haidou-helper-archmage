"""互刷急速进度条浮窗与纯截屏急速识别测试。"""

import os

from PySide6.QtWidgets import QApplication

from lolhex.data import loop_guides
from lolhex.vision import haste
from lolhex.vision.ocr import TextLine


def test_parse_haste_lines_and_region():
    x0, y0, x1, y1 = haste.stat_panel_region(1920, 1080)
    assert 0 <= x0 < x1 <= 1920 and 0 <= y0 < y1 <= 1080
    assert (x0, y0, x1, y1) == (420, 885, 873, 1080)

    lines = [
        TextLine("105", 1.0, (93, 36, 124, 55)),
        TextLine("598", 1.0, (168, 36, 200, 55)),
        TextLine("89", 1.0, (73, 60, 116, 79)),
        TextLine("52", 1.0, (148, 59, 192, 80)),
        TextLine("0.84", 1.0, (73, 85, 129, 104)),
        TextLine("区115", 0.86, (148, 85, 199, 104)),
        TextLine("0%", 0.99, (92, 109, 121, 128)),
        TextLine("325", 1.0, (166, 110, 200, 128)),
    ]
    assert haste.parse_haste_lines(lines) == 115

    # 没有暴击百分数锚点时不误认
    assert haste.parse_haste_lines(lines[:-2]) is None

    # 纯数字正常读取
    zero_lines = [
        TextLine("0.84", 1.0, (73, 85, 129, 104)),
        TextLine("0", 0.99, (175, 85, 199, 104)),
        TextLine("0%", 0.99, (92, 109, 121, 128)),
    ]
    assert haste.parse_haste_lines(zero_lines) == 0


def test_loop_guides_numeric_thresholds():
    anivia = loop_guides.get_guide("34")
    assert anivia["target_haste"] == 140 and anivia["pure_haste"] == 94
    fizz = loop_guides.get_guide("105")
    assert fizz["target_haste"] == 114 and fizz["pure_haste"] == 77
    ashe = loop_guides.get_guide("22")
    assert ashe["target_haste"] == 207 and ashe["pure_haste"] == 135
    mf = loop_guides.get_guide("21")
    assert mf["target_haste"] == 242 and mf["pure_haste"] == 155
    ekko = loop_guides.get_guide("245")
    assert ekko["target_haste"] == 297 and ekko["pure_haste"] == 297 and ekko["requires_pure"] is True
    blitz = loop_guides.get_guide("53")
    assert blitz["target_haste"] == 220 and blitz["pure_haste"] == 143


def test_loop_hud_bar_status_and_measure():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    QApplication.instance() or QApplication([])
    from lolhex.ui.overlay import LoopHudBar

    bar = LoopHudBar()
    anivia = loop_guides.get_guide("34")

    txt, _, _ = bar._haste_status(anivia, 0)
    assert txt == "急速 0/140（差140）"
    txt, _, _ = bar._haste_status(anivia, 115)
    assert txt == "急速 115/140（差25）"
    txt, _, border = bar._haste_status(anivia, 145)
    assert txt == "急速 145/140（已达标）" and border.green() > border.red()
    txt, _, _ = bar._haste_status(anivia, None)
    assert txt == "急速 --/140"
    txt, _, _ = bar._haste_status({"target_haste": None, "threshold": "低门槛爽局"}, 50)
    assert txt == "低门槛爽局"

    ekko = loop_guides.get_guide("245")
    txt, _, _ = bar._haste_status(ekko, None)
    assert txt == "急速 --/297（需术师）"
    txt, _, _ = bar._haste_status(ekko, 200)
    assert txt == "急速 200/297（差97·需术师）"
    txt, _, border = bar._haste_status(ekko, 300)
    assert txt == "急速 300/297（已达标·需术师）" and border.green() > border.red()

    bw, bh, title, st = bar._measure_bar("ingame", "艾尼维亚", anivia, 115)
    assert 160 <= bw <= 340 and bh == 32 and title == "" and st == "急速 115/140（差25）"
    cw, ch, ctitle, cst = bar._measure_bar("client", "艾尼维亚", anivia, 0)
    assert 160 <= cw <= 340 and ch == 32 and ctitle == "" and cst == "急速 0/140（差140）"


def test_loop_hud_bar_default_drag_save_reset_and_lock(tmp_path, monkeypatch):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    monkeypatch.setenv("ARAMHEX_HOME", str(tmp_path))
    QApplication.instance() or QApplication([])
    from lolhex.config import Settings
    from lolhex.ui.overlay import LoopHudBar
    from lolhex.vision import window as win

    cfg_path = tmp_path / "config.json"
    settings = Settings()
    bar = LoopHudBar(settings)
    crect = win.Rect(100, 50, 1280, 720)
    grect = win.Rect(0, 0, 1920, 1080)

    # 选英雄默认位置必须在顶部「可用」备选栏下方（不遮挡 0..0.11*H）
    cl, ct = bar._compute_pos("client", crect, 520, 56)
    assert ct > crect.top + int(crect.height * 0.40)

    # 保存位置后可持久化并在重新加载时生效；非法值会被过滤
    bar._mode = "client"
    bar._save_pos(crect.left + 120, crect.top + 300, crect, 520, 56)
    reloaded = Settings.load(cfg_path)
    assert "client" in reloaded.loop_hud_pos
    bar2 = LoopHudBar(reloaded)
    nl, nt = bar2._compute_pos("client", crect, 520, 56)
    assert abs(nl - (crect.left + 120)) <= 1 and abs(nt - (crect.top + 300)) <= 1

    # 对局与选英雄位置互不干扰
    gl, gt = bar2._compute_pos("ingame", grect, 500, 54)
    assert gt > grect.top + int(grect.height * 0.70)

    # 锁定、透明度与重置
    bar2.set_locked(True, save=True)
    assert Settings.load(cfg_path).loop_hud_locked is True
    bar2.set_opacity(45, save=True)
    assert Settings.load(cfg_path).loop_hud_opacity == 45
    bar2.set_opacity(150, save=True)
    assert Settings.load(cfg_path).loop_hud_opacity == 100
    bar2.set_opacity(-10, save=True)
    assert Settings.load(cfg_path).loop_hud_opacity == 0
    bar2.reset_position("client")
    assert "client" not in Settings.load(cfg_path).loop_hud_pos

    # 脏配置清理
    cfg_path.write_text(
        '{"loop_hud_locked": "bad", "loop_hud_opacity": 999, "loop_hud_pos": {"client": [2.5, -1], "ingame": [0.25, 0.75]}}',
        encoding="utf-8",
    )
    cleaned = Settings.load(cfg_path)
    assert cleaned.loop_hud_locked is False
    assert cleaned.loop_hud_opacity == 90
    assert cleaned.loop_hud_pos == {"ingame": [0.25, 0.75]}
