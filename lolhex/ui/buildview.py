"""出装、召唤师技能的富文本（主窗口和浮窗共用）：装备和召唤师技能都只放图标。
图标还没下载好时先显示名字，下载完 IconCache.version 变化后界面重新渲染。"""

from __future__ import annotations
from html import escape

GRAY = "#8b93a7"


def _pct(x) -> str:
    return "—" if x is None else f"{x * 100:.1f}%"


def _img(path: str, size: int) -> str:
    return f'<img src="{path}" width="{size}" height="{size}" align="middle">'


def item(icons, it: dict, size: int) -> str:
    """装备：只放图标（还没下载好时临时用名字）。"""
    p = icons.local("item", it.get("id"), it.get("icon")) if icons else None
    return _img(p, size) if p else (it.get("name") or it.get("id") or "")


def spell_pair(icons, row: dict, size: int) -> str:
    """召唤师技能组合：只放图标（没下载好时临时用名字）。"""
    out = []
    for s in row.get("spells") or []:
        p = icons.local("spell", s.get("id"), s.get("icon")) if icons and s.get("id") else None
        out.append(_img(p, size) if p else s.get("name", ""))
    return "&nbsp;".join(out)


def skills_line(d: dict, show_win: bool) -> str | None:
    """加点只写主副：「主 Q · 副 E」（不列逐级加点）。"""
    sk = d.get("skills") or []
    mx = [k for k in (sk[0].get("max") or []) if k in "QWE"] if sk else []
    if not mx:
        return None
    s = "<b>加点</b>　主 " + mx[0] + (" · 副 " + mx[1] if len(mx) > 1 else "")
    if show_win and sk[0].get("win") is not None:
        s += f" <span style='color:{GRAY}'>{_pct(sk[0]['win'])}</span>"
    return s


def lines(d: dict, icons, show_win: bool, size: int = 24, compact: bool = False) -> list[str]:
    """出装相关的几行：召唤师技能（有数据时）、核心三件（最多 3 套）、鞋子、出门装。compact=浮窗（图标小一号、行更紧凑）。"""
    b = d.get("builds") or {}
    wr = (lambda x: f" <span style='color:{GRAY}'>{_pct(x)}</span>") if show_win else (lambda x: "")
    out = []
    sums = d.get("summoners") or []  # panel.sort_summoners 已经筛好（出场 ≥3% 且 ≥1000 局、按胜率、最多三组）
    if sums and d.get("summoner_source"):
        out.append("<span style='color:" + GRAY + "'>召唤师技能：" + escape(d["summoner_source"])
                   + " · " + escape(str(d.get("summoner_source_date") or "日期未知")) + "</span>")
    def stat(s):  # 胜率在前（按胜率排的），排得下就带上出场；关了显示胜率只写出场
        return (f"胜率 {_pct(s.get('win'))} · " if show_win else "") + f"出场 {_pct(s.get('pick'))}"
    if sums and compact:  # 浮窗：一组一行，第一行带标题，第二行对齐
        for i, s in enumerate(sums):
            head = "<b>召唤师技能</b>　" if i == 0 else "<span style='color:transparent'><b>召唤师技能</b></span>　"
            out.append(head + spell_pair(icons, s, size) + f" <span style='color:{GRAY}'>{stat(s)}</span>")
    elif sums:
        out.append("<b>召唤师技能</b>")
        out.extend(f"　{spell_pair(icons, s, size)} <span style='color:{GRAY}'>{stat(s)}</span>" for s in sums)

    its = (d.get("item_stats") or [])[: 4 if compact else 6]
    if its:  # 统计数据里的装备（数据里有 hero_items.json 才有）
        out.append("<b>常出装备</b>　" + "　".join(item(icons, x["item"], size) + wr(x.get("win")) for x in its))

    def core(c):
        separator = " → " if c.get("ordered") is True else " + "
        return separator.join(item(icons, x, size) for x in c.get("items") or []) + wr(c.get("win"))
    cores = b.get("core") or []
    if cores:  # 标出用的是哪档（前 5% 或全体）：官方资料写明时总是标，否则只在选了分段时标
        band = d.get("core_band")
        out.append("<b>核心三件</b>" + (f" <span style='color:{GRAY}'>{escape(band)}</span>" if band else ""))
        out.extend("　" + core(c) for c in cores[:3])
    shoes = (b.get("shoes") or [])[:2]
    if shoes:
        out.append("<b>鞋子</b>　" + "　".join(item(icons, x["item"], size) + wr(x.get("win")) for x in shoes))
    if b.get("start"):
        s = b["start"][0]
        out.append("<b>出门装</b>　" + " + ".join(item(icons, x, size) for x in s.get("items") or []) + wr(s.get("win")))
    return out


def _insights_tag(d: dict, compact: bool) -> str:
    meta = d.get("insights_meta") or {}
    date = str(meta.get("data_date") or "").strip()
    patch = str(meta.get("patch") or "").strip()
    short_date = date[5:] if len(date) == 10 and date[4] == "-" else date
    if compact:
        return short_date or patch
    parts = [p for p in (patch, short_date) if p]
    return " · ".join(parts)


def styles_lines(d: dict, icons, show_win: bool, size: int = 24, compact: bool = False) -> list[str]:
    """补充数据中的出装流派（流派名、占比、胜率、核心三件及出门装/鞋/后续）。"""
    styles = d.get("styles") or []
    if not styles:
        return []
    tag = _insights_tag(d, compact)
    head = "<b>出装流派</b>" + (f" <span style='color:{GRAY}'>参考 {escape(tag)}</span>" if tag else "")
    out = [head]
    for st in styles[: 2 if compact else 3]:
        label = escape(str(st.get("label") or ""))
        cores = st.get("cores") or []
        if not cores:
            continue
        if compact:
            c = cores[0]
            seq = "→".join(item(icons, x, size) for x in c.get("items") or [])
            meta_parts = []
            if show_win and c.get("win_rate") is not None:
                meta_parts.append(_pct(c["win_rate"]))
            if st.get("share") is not None:
                meta_parts.append(f"占{_pct(st['share'])}")
            tail = f" <span style='color:{GRAY}'>{' · '.join(meta_parts)}</span>" if meta_parts else ""
            out.append(f"　<b>{label}</b> {seq}{tail}")
            continue
        meta_parts = []
        if st.get("share") is not None:
            meta_parts.append(f"占比 {_pct(st['share'])}")
        if show_win and st.get("win_rate") is not None:
            meta_parts.append(f"胜率 {_pct(st['win_rate'])}")
        tail = f" <span style='color:{GRAY}'>{' · '.join(meta_parts)}</span>" if meta_parts else ""
        out.append(f"　<b>{label}</b>{tail}")
        for idx, c in enumerate(cores[:2]):
            seq = " → ".join(item(icons, x, size) for x in c.get("items") or [])
            c_parts = []
            if show_win and c.get("win_rate") is not None:
                c_parts.append(f"胜率 {_pct(c['win_rate'])}")
            if c.get("pick_rate") is not None:
                c_parts.append(f"选取 {_pct(c['pick_rate'])}")
            c_tail = f" <span style='color:{GRAY}'>{' · '.join(c_parts)}</span>" if c_parts else ""
            out.append(f"　　{seq}{c_tail}")
            if idx == 0:
                extras = []
                if c.get("starters"):
                    extras.append(f"<span style='color:{GRAY}'>出门</span> "
                                  + "+".join(item(icons, x, max(18, size - 4)) for x in c["starters"]))
                if c.get("boots"):
                    extras.append(f"<span style='color:{GRAY}'>鞋</span> "
                                  + item(icons, c["boots"], max(18, size - 4)))
                if c.get("later"):
                    extras.append(f"<span style='color:{GRAY}'>后续</span> "
                                  + " ".join(item(icons, x, max(18, size - 4)) for x in c["later"][:5]))
                if extras:
                    out.append("　　" + "　".join(extras))
    return out


def combos_lines(d: dict, show_win: bool, compact: bool = False) -> list[str]:
    """补充数据中的高胜率海克斯双选组合。"""
    combos = d.get("combos") or []
    if not combos:
        return []
    tag = _insights_tag(d, compact)
    green = "#4fd18b" if compact else "#2e9d5b"
    head = "<b>海克斯组合</b>" + (f" <span style='color:{GRAY}'>参考 {escape(tag)}</span>" if tag else "")
    out = [head]
    for cb in combos[: 3 if compact else 6]:
        names = " + ".join(escape(str(a.get("name") or a.get("id") or "")) for a in cb.get("augments") or [])
        wr = (f" <b style='color:{green}'>{_pct(cb.get('win_rate'))}</b>"
              if show_win and cb.get("win_rate") is not None else "")
        out.append(f"　{names}{wr}")
    return out


YIXIAODONG_TITLE = "以小东装备推荐"


def _strip_creator_prefix(label: str) -> str:
    for prefix in ("以小冬 · ", "以小东 · ", "以小冬·", "以小东·"):
        if label.startswith(prefix):
            return label[len(prefix):].strip()
    return label


def custom_builds_lines(
    d: dict,
    icons,
    size: int = 24,
    compact: bool = False,
    *,
    include_header: bool = True,
    show_augments: bool | None = None,
) -> list[str]:
    """以小东装备推荐（加点 / 出门装 / 核心顺序 / 可选装备 / 推荐海克斯）。"""
    cbs = d.get("custom_builds") or []
    if not cbs:
        return []
    if show_augments is None:
        show_augments = not compact
    accent = "#f0c85a" if compact else "#b7791f"
    out = [f"<b style='color:{accent}'>{YIXIAODONG_TITLE}</b>"] if include_header else []
    for idx, cb in enumerate(cbs):
        if idx > 0:
            out.append(
                "<span style='color:#4a5368'>──────────────</span>"
                if compact
                else "<hr style='border:none;border-top:1px solid #e2e6ee;margin:6px 0'>"
            )
        raw_label = str(cb.get("label") or YIXIAODONG_TITLE)
        title = escape(_strip_creator_prefix(raw_label) or raw_label)
        skill_order = str(cb.get("skill_order") or "").strip()
        if compact and skill_order:
            out.append(f"<b style='color:{accent}'>{title}</b> <span style='color:{GRAY}'>加点 {escape(skill_order)}</span>")
        else:
            out.append(f"<b style='color:{accent}'>{title}</b>")
            if skill_order:
                out.append(f"　<span style='color:{GRAY}'>加点</span>　{escape(skill_order)}")
        for row in cb.get("rows") or []:
            rt = escape(str(row.get("title") or ""))
            sep = str(row.get("sep") or " ")
            seq = escape(sep).join(item(icons, x, size) for x in row.get("items") or [])
            if seq:
                if compact:
                    out.append(f"　<span style='color:{GRAY}'>{rt}</span> {seq}")
                else:
                    out.append(f"　<span style='color:{GRAY}'>{rt}</span>　{seq}")
        if show_augments:
            augs = cb.get("augments") or []
            if augs:
                names = "、".join(escape(str(a.get("name") or a.get("id") or "")) for a in augs[: 6 if compact else 9])
                if compact:
                    out.append(f"　<span style='color:{GRAY}'>推荐海克斯</span> {names}")
                else:
                    out.append(f"　<span style='color:{GRAY}'>推荐海克斯</span>　{names}")
    return out


def loop_guide_lines(d: dict, compact: bool = False) -> list[str]:
    """英雄套路互刷参考（加点要点与门槛）。"""
    g = d.get("loop_guide")
    if not g:
        return []
    accent = "#f0c85a" if compact else "#b7791f"
    route = escape(str(g.get("route") or ""))
    combo = escape(str(g.get("combo") or ""))
    tip = escape(str(g.get("skill_tip") or ""))
    th = escape(str(g.get("threshold") or ""))
    if compact:
        return [
            f"<b style='color:{accent}'>互刷参考</b> {route} · {combo}",
            f"　<span style='color:{GRAY}'>加点</span> {tip}　<span style='color:{GRAY}'>门槛</span> {th}",
        ]
    return [
        f"<b style='color:{accent}'>互刷参考</b> <span style='color:{GRAY}'>大法师 / 纯粹主义者 - 术师 / 超负荷</span>",
        f"　<b>{route}</b> · {combo}",
        f"　<span style='color:{GRAY}'>加点</span> {tip}",
        f"　<span style='color:{GRAY}'>门槛</span> {th}",
    ]
