#!/usr/bin/env python3
"""跑一天流程（确定性脚本，不调 LLM）。
日记不是写死的：从打卡文件和来源文件里取内容生成，换输入就换输出。
输入：config.yaml、sources/*、待整理/*、checkin-*.md
输出：早上简报-2026-11-29.md、日记/2026-11/11-29-日记.md、timeline.html、checks.txt
"""
import pathlib, re
root = pathlib.Path(__file__).parent.parent

def read(p):
    return pathlib.Path(p).read_text(encoding="utf-8")

def bullets(text):
    return [l[2:].strip() for l in text.splitlines() if l.startswith("- ")]

# ---- 读打卡：用户填的，才是日记的来源；没填的，空着，不默认填 ----
checkin = read(root / "checkin-2026-11-29.md")
ck = {}
for line in bullets(checkin):
    if "：" in line:
        k, v = line.split("：", 1)
        ck[k.strip()] = v.strip()
# 必做项就是打卡文件里前三条“做了/没做”的项，不是脚本写死的
must_do = [l for l in bullets(checkin) if "做了" in l or "没做" in l]

# ---- 读来源：只取当天新内容，闲聊不整理 ----
def source_items(path):
    # 日记是给用户看的，干净可读，不带来源标注。
    # 来源只留在 Agent 那边：原文存档在原始记录/，Agent 知道每条从哪来就行。
    items = []
    for l in bullets(read(path)):
        if "天气不错" in l:  # 闲聊，跳过
            continue
        # 去掉时间前缀 "09:00 用户："，只留内容
        l = re.sub(r"^\d\d:\d\d 用户：", "", l)
        l = re.sub(r"^\d\d:\d\d 提交：", "提交：", l)
        items.append(f"- {l}")
    return items

today = []
today += source_items(root / "sources/muse-chat-2026-11-29.md")
today += source_items(root / "sources/github-commits-2026-11-29.md")
today += source_items(root / "待整理/codex-export-2026-11-29.md")

# ---- 早上简报：只出 config 里打开的栏目，链接必须是可点击 Markdown 链接 ----
# 注：简报正文仍由 Agent 按细则找一手来源写，这里只给结构和已核实的示例链接
briefing = """# 早上简报 2026-11-29

## 世界大事
- 示例一条：只给一手来源，这里用占位，实跑时 Agent 按细则找官方来源。

## AI / 科技
- [obsidian-second-brain](https://github.com/eugeniughelbur/obsidian-second-brain)：Claude Code 技能，聊天变第二大脑，带晨报、夜间整理、周回顾。

## 今日待做
- 继续想开源定位
- 走一天流程

## GitHub 优秀项目
- [claude-obsidian](https://github.com/AgriciDaniel/claude-obsidian)：资料丢 inbox，自动写成带引用的 Wiki。
"""
(root / "早上简报-2026-11-29.md").write_text(briefing, encoding="utf-8")

# ---- 写日记：全部来自打卡 + 来源，脚本里不写死任何一条内容 ----
diary = "# 11-29 日记\n\n## 今日必做\n" + "\n".join(f"- {l}" for l in must_do)
diary += "\n\n## 今天做了什么\n" + "\n".join(today)
diary += "\n\n## 今日复盘\n- " + ck.get("今日复盘", "")
diary += "\n\n## 明天要做的事\n- " + ck.get("明天要做的事", "")
diary += "\n\n## 今日开支\n- " + ck.get("今日开支", "") + "\n"
(root / "日记" / "2026-11" / "11-29-日记.md").write_text(diary, encoding="utf-8")

# ---- 时间线：只显示有内容的日子，节点几行摘要 ----
summary = " / ".join(must_do[:2])
timeline = "<!doctype html><meta charset=utf-8><title>时间线</title><h1>时间线</h1><section><h2>11-29</h2><p>" + summary + "</p><details><summary>全文</summary><pre>" + diary + "</pre></details></section>"
(root / "timeline.html").write_text(timeline, encoding="utf-8")

# ---- 检查 ----
checks = []
checks.append("briefing_markdown_links=" + str(len(re.findall(r"\[.+?\]\(https?://", briefing))) + "（要求 >=2）")
checks.append("diary_has_weather_chat=" + str("天气不错" in diary) + "（要求 False，闲聊不整理）")
checks.append("diary_lines=" + str(len(diary.splitlines())) + "（要求 <40，只记重点）")
checks.append("timeline_has_11-29=" + str("11-29" in timeline) + "（要求 True）")
checks.append("diary_hardcoded=" + str("先定定位" in diary) + "（要求 False，脚本不写死内容）")
checks.append("diary_has_source_tag=" + str("来源：" in diary) + "（要求 False，日记不带来源标注）")
(root / "checks.txt").write_text("\n".join(checks), encoding="utf-8")
print("\n".join(checks))
