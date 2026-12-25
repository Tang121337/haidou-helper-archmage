"""英雄套路互刷参考表（加点要点与技能急速参考门槛）。

用于：
1. 选到对应英雄时，在主窗口「出装与加点」页与游戏内浮窗提前展示加点要点（避免先点错技能）；
2. 三选一 / 四选一刷出「大法师」「纯粹主义者 - 术师」「超负荷」等互刷核心卡时，在卡片和面板上醒目提醒。
"""

from __future__ import annotations

from html import escape

# 触发互刷提醒的核心海克斯 ID（均已在本地 augments.json 核对）
LOOP_AUGMENTS: dict[str, str] = {
    "2087": "大法师",
    "2018": "纯粹主义者 - 术师",
    "2123": "超负荷",
}

# 触发优先级：同时出现多张时优先以「大法师」>「纯粹主义者 - 术师」>「超负荷」为主标题
_PRIORITY = ("2087", "2018", "2123")


def _g(
    combo: str,
    route: str,
    skill_tip: str,
    threshold: str,
    target_haste: int | None = None,
    pure_haste: int | None = None,
) -> dict:
    return {
        "combo": combo,
        "route": route,
        "skill_tip": skill_tip,
        "threshold": threshold,
        "target_haste": target_haste,
        "pure_haste": pure_haste,
    }


_GROUPED_FLEX = _g(
    "对应双技能循环",
    "看具体玩法卡",
    "优先按玩法卡，不要照搬常规加点",
    "常见集中在约 170~275",
    170,
    None,
)

HERO_LOOP_GUIDES: dict[str, dict] = {
    "22": _g("无限水晶箭", "E/R", "2 级 R、2 级 E（或 3 级 R、4 级 E；另可满 E、1 级 R）", "约 196~230（2R2E 约 213，纯粹约 135~139；3R4E 约 230+）", 196, 135),
    "53": _g("无限钩 / 无限沉默大招", "W/Q 或 W/R", "W/R 满级 W、满级 R；W/Q 路线分开点", "W/Q 约 250；W/R 约 300~345，纯粹约 186~208", 250, 208),
    "8": _g("无限血池 / 遁地", "W/E", "满级 W、1 级 E", "约 150~172，纯粹约 100~114", 172, 114),
    "12": _g("无限击飞", "Q/W", "Q、W 拉满", "约 186，纯粹约 123~127", 186, 123),
    "51": _g("无限狙击", "W/R", "W 只点 1 级、R 满级；W 点满反而更难", "约 271~279，纯粹约 171~175", 279, 175),
    "26": _g("无限炸弹", "Q/W", "Q 1 级、W 满", "约 72~100，纯粹约 47~67，最容易成型之一", 100, 67),
    "40": _g("无限龙卷风", "Q/E", "Q 满、E 1 级", "约 155~165，纯粹约 110", 165, 110),
    "126": _g("无限大炮", "Q/E", "4 级 Q、满级 E", "约 186，纯粹约 123", 186, 123),
    "23": _g("无限旋风斩 / 旋转陀螺", "Q/E", "Q 满、E 1 级，别急着升 E", "约 193~200，纯粹约 127", 193, 127),
    "92": _g("无限眩晕", "W/E", "W 满、E 只点 4 级", "约 170~180，纯粹约 113", 170, 113),
    "78": _g("无限壁咚 / 连续控制", "W/E", "满级 W（5 级）、3 级 E", "约 180~193，纯粹约 127", 193, 127),
    "202": _g("W/E 互刷 / 连续大招", "W/E 或 E/R", "W/E：1 级 W、满级 E；E/R：1 级 E、3 级 R", "W/E 约 177；E/R 约 250", 177, None),
    "888": _g("无限大招 / 无限救人", "W/R 或 W/Q", "第一套 W 1 级、R 满；第二套 W/Q 均满", "W/R 带纯粹约 280；W/Q 带纯粹约 233", 233, 233),
    "81": _g("无限位移 / 居家办公", "W/E 或 E/R", "W/E 拉满；E/R 为 1 级 E、3 级 R", "W/E 约 450，纯粹约 250；E/R 刚需纯粹，约 400~435", 450, 250),
    "555": _g("无限游龙 / 连续位移控制", "W/E", "4 级 W、满级 E", "约 190~234，纯粹约 125~150", 190, 125),
    "164": _g("连续钩锁", "W/E", "W 1 级、E 5 级", "约 190", 190, None),
    "99": _g("连续控制", "Q/E", "Q、E 拉满", "约 129，纯粹约 87", 129, 87),
    "101": _g("连续炮轰", "W/E", "W 4 级、E 5 级", "约 190，纯粹约 125", 190, 125),
    "48": _g("无限柱子", "W/E", "4 级 W、满级 E", "约 190~200，纯粹约 131", 200, 131),
    "105": _g("无限穿插 / 来回穿梭", "Q/E", "1 级 Q、满级 E", "约 147，纯粹约 98", 147, 98),
    "107": _g("不死流回血解控", "W/E", "满级 W、满级 E", "约 190~234，纯粹约 150", 234, 150),
    "17": _g("无限蘑菇", "W/R", "满级 W、满级 R（3 级）", "单大法师约 250 可高频（完全无限约 418），纯粹约 242", 250, 242),
    "59": _g("无限旗子", "W/E", "常见 W 满、E 1 级；另一套 W/E 均满", "约 213~230，纯粹约 139", 213, 139),
    "55": _g("无限匕首", "Q/W", "Q 1 级、W 满", "约 190，纯粹约 125", 190, 125),
    "34": _g("无限冰墙", "Q/W", "Q 1 级、W 满", "约 140，纯粹约 94~95", 140, 94),
    "136": _g("无限黑洞 / 高频 E", "W/E", "W、E 拉满", "约 242，纯粹约 155", 242, 155),
    "222": _g("无限核弹 / 无限大招", "E/R", "E 1 级、R 3 级", "约 485，纯粹约 270~280，偏难", 485, 280),
    # 新增（来自 34 套大法师黑科技清单 BV1rxULznEND）
    "245": _g("无限大招", "W/R", "1 级 W、满级 R（需联动纯粹）", "需联动纯粹约 300", 300, 300),
    "60": _g("无限蜘蛛", "W/E", "满级 W、1 级 E", "约 234，纯粹约 150", 234, 150),
    "876": _g("无限丢球", "W/E", "3 级 W、满级 E", "约 234，纯粹约 150", 234, 150),
    "21": _g("无限胶黏", "W/E", "满级 W、满级 E", "约 242，纯粹约 155", 242, 155),
    "42": _g("无限灼烧", "W/E", "满级 W、满级 E", "约 193，纯粹约 127", 193, 127),
    "102": _g("无限吐痰", "W/E", "满级 W、3 级 E", "约 186，纯粹约 123", 186, 123),
    "901": _g("无限火球", "W/E", "1 级 W、满级 E", "约 241，纯粹约 155", 241, 155),
    "950": _g("无限放狗", "Q/E", "4 级 Q、2 级 E", "约 100，纯粹约 67", 100, 67),
    "143": _g("无限缠绕", "W/E", "4 级 W、满级 E", "约 200，纯粹约 131", 200, 131),
    "121": _g("飞天苍蝇", "W/E", "满级 W、满级 E", "约 275，纯粹约 173", 275, 173),
    "18": _g("无限飞天", "Q/W", "满级 Q、4 级 W", "约 202，纯粹约 132", 202, 132),
    "72": _g("无限扔石头", "W/Q", "3 级 W、1 级 Q", "约 176，纯粹约 117", 176, 117),
    # 通用参考行：亚恒
    "904": dict(_GROUPED_FLEX),
}


def get_guide(hero_id: str | None) -> dict[str, str] | None:
    if not hero_id:
        return None
    g = HERO_LOOP_GUIDES.get(str(hero_id))
    return dict(g) if g else None


def match_slot(hero_id: str | None, augment_id: str | None) -> dict[str, str] | None:
    if not augment_id or str(augment_id) not in LOOP_AUGMENTS:
        return None
    g = get_guide(hero_id)
    if not g:
        return None
    aid = str(augment_id)
    return {**g, "augment_id": aid, "augment_name": LOOP_AUGMENTS[aid]}


def build_offer_tip(hero_id: str | None, slots: list[str | None]) -> dict | None:
    guide = get_guide(hero_id)
    if not guide:
        return None
    matched = [aid for aid in (str(s) for s in slots if s) if aid in LOOP_AUGMENTS]
    if not matched:
        return None
    unique_ids = sorted(set(matched), key=lambda x: _PRIORITY.index(x) if x in _PRIORITY else 99)
    triggers = [LOOP_AUGMENTS[aid] for aid in unique_ids]
    return {**guide, "trigger_ids": unique_ids, "triggers": triggers}


def format_offer_banner(tip: dict | None, *, html_out: bool = False) -> str:
    if not tip:
        return ""
    triggers = " / ".join(tip.get("triggers") or [])
    head = f"互刷提醒（命中：{triggers}）：{tip['route']} · {tip['combo']}"
    body = f"加点：{tip['skill_tip']} ｜ 门槛：{tip['threshold']}"
    if html_out:
        return f"<b>{escape(head)}</b><br>{escape(body)}"
    return f"{head}｜{body}"
