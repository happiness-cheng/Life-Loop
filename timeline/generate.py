#!/usr/bin/env python3
"""最小时间线生成：读 examples/日记/*.md，每篇一个节点，只显示有内容的日子。"""
import pathlib

diary_dir = pathlib.Path(__file__).parent.parent / "examples" / "日记"
out = pathlib.Path(__file__).parent / "timeline.html"

nodes = []
for p in sorted(diary_dir.glob("*-日记.md")):
    text = p.read_text(encoding="utf-8")
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    summary = " / ".join(lines[2:5]) if len(lines) > 2 else ""
    nodes.append(f"<section><h2>{p.stem}</h2><p>{summary}</p><details><summary>全文</summary><pre>{text}</pre></details></section>")

html = "<!doctype html><meta charset=utf-8><title>时间线（示例）</title><h1>时间线</h1>" + "\n".join(nodes)
out.write_text(html, encoding="utf-8")
print(f"nodes={len(nodes)} -> {out}")

# 主题时间线：按 themes.json 的顺序生成，每主题一页 + 总览页
import json
data = json.loads((pathlib.Path(__file__).parent / "themes.json").read_text(encoding="utf-8"))
themes_dir = pathlib.Path(__file__).parent / "themes"
themes_dir.mkdir(exist_ok=True)
links = []
for key in data["order"]:
    t = data["themes"][key]
    secs = "".join(
        f"<section><h2>{n['date']}</h2><p>{n['summary']}</p>"
        f"<details><summary>当天做的那部分</summary><p>{n['detail']}</p></details></section>"
        for n in t["nodes"]
    )
    page = f"<!doctype html><meta charset=utf-8><title>{t['name']}</title><h1>{t['name']}</h1><p><a href='../index.html'>← 总览</a></p>{secs}"
    (themes_dir / f"{key}.html").write_text(page, encoding="utf-8")
    links.append(f"<li><a href='themes/{key}.html'>{t['name']}</a>（{len(t['nodes'])} 天）</li>")
    print(f"theme {key}: {len(t['nodes'])} nodes")
index = "<!doctype html><meta charset=utf-8><title>总览</title><h1>主题时间线</h1><ul>" + "".join(links) + "</ul>"
(themes_dir.parent / "index.html").write_text(index, encoding="utf-8")
print(f"index -> {themes_dir.parent / 'index.html'}")
