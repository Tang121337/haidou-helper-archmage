# 海斗小助手大法师版

基于开源项目 **[czgreat/aramhex](https://github.com/czgreat/aramhex)**（`v1.3.2`）二次修改的英雄联盟「海克斯大乱斗」个人定制版桌面助手。

> ### 🙏 源库出处与致谢
> - **原项目**：衷心感谢原作者 **[@czgreat](https://github.com/czgreat)** 开源的 **[czgreat/aramhex](https://github.com/czgreat/aramhex)**（MIT 协议）！本仓库所有核心屏幕识别、海克斯推荐算法、PySide6 悬浮层框架及工程设计均源自原项目。
> - **统计数据**：感谢 **[czgreat/aramhex-data](https://github.com/czgreat/aramhex-data)**（CC BY-NC 4.0 协议）提供的海克斯大乱斗公开统计数据。
> - 本改版已按原项目要求更换软件名称与独立图标，完整保留原 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。本改版为个人学习与自用定制，非原项目官方版本，亦与腾讯、Riot Games 无关。

---

## 本改版新增功能

在保留原项目全部核心功能（纯截屏识别、不连 LCU / 不读内存 / 不注入、胜率统计与海克斯三选一推荐）的基础上，补充了以下特性：

1. **「大法师模块」独立分栏 & 47 套互刷总表（海斗 4.0）**（[loop_guides.py](lolhex/data/loop_guides.py)、[buildview.py](lolhex/ui/buildview.py)）
   - 收录《大法师互刷总表 47套 · 海斗 4.0》全部 47 套方案（46 位英雄，机器人含 `Q/W` 与 `W/R` 两套；艾克、烈娜塔、EZ 标注单大法师「刷不动，需拿术师」），完整展示准确技能等级、急速门槛与双套出装（只有大法师 / 大法师 + 纯粹主义者 - 术师）。
   - 主窗口新增独立标签页 `大法师模块`，与常规 `出装与加点`、`设置` 完全分开（互刷急速进度条设置统一收归 `大法师模块` 页底）；局内浮窗在收录英雄下提供 `常规推荐 / 大法师模块` 一键切换（点击不抢游戏焦点）。
   - 游戏内浮层与三选一卡片已移除冗长互刷提醒弹窗，仅保留精简的技能急速差值提示（`⚡ 急速 当前/目标（差N）`）；主窗口「海克斯选择」页仍保留选卡提醒。
2. **纯截屏 OCR 技能急速条（LoopHudBar）**（[haste.py](lolhex/vision/haste.py)）
   - 仅通过游戏属性栏截屏 OCR 读取当前技能急速，**零客户端/2999 接口、零内存读取**。
   - 以精简胶囊样式仅显示缺多少技能急速（如 `急速 115/140（差25）`），支持自由拖动并分模式（选英雄 / 对局中）保存位置、支持 `0–100%` 透明度调节，以及浮窗 / 托盘 / 大法师模块三处同步锁定与解锁（锁定时完全鼠标穿透）。
3. **「以小东装备推荐」独立分栏**（[custom_builds.py](lolhex/data/custom_builds.py)、[buildview.py](lolhex/ui/buildview.py)）
   - 主窗口新增独立标签页 `以小东装备推荐`，与常规 `出装与加点` 完全分开；局内浮窗在收录英雄下提供 `常规推荐 / 以小东装备推荐` 一键切换（点击不抢游戏焦点）。
4. **统计数据版本提示修复**（[data_status.py](lolhex/ui/data_status.py)）
   - 修复统计数据版本号（如 `16.24`）高于游戏客户端识别版本（如 `16.23`）时误报“统计数据还没更新”的问题。

---

## 下载与使用

- 前往本仓库的 **[Releases](https://github.com/Tang121337/haidou-helper-archmage/releases)** 下载最新便携版压缩包（`HaidouHelper-Archmage-Portable-*.zip`）。
- 解压后双击 `AramHex.exe` 即可运行（便携版配置与下载的统计数据保存在同目录 `userdata/` 文件夹，删除整个目录即可卸载）。
- 游戏画面请设为 **无边框** 或 **窗口化**；Windows SmartScreen 提示时点「更多信息」→「仍要运行」。

---

## 从源码运行

Windows 10/11 64 位，Python 3.12 / 3.13：

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m lolhex
.venv\Scripts\python -m pytest
```

> 说明：从源码运行或自行打包版本直接从 [czgreat/aramhex-data](https://github.com/czgreat/aramhex-data) 更新公开统计数据，不连接原项目官网的查分、自动更新与日志上传服务。

---

## 协议与版权声明

- 源码遵循 **[MIT License](LICENSE)**（`Copyright (c) 2026 czgreat`）。
- 公开统计数据遵循 **[CC BY-NC 4.0](https://github.com/czgreat/aramhex-data/blob/main/LICENSE)**（仅限非商业用途）。
- 第三方开源组件清单见 [NOTICE.md](NOTICE.md)。
- 英雄、海克斯、装备名称与图标版权归腾讯及原权利人所有；本工具仅供个人学习与游戏辅助参考。
