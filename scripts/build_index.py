#!/usr/bin/env python3
"""扫描仓库，生成 index.html（单页浏览入口）。零依赖。"""
import pathlib, json, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "__pycache__", "assets/generated"}

def tree():
    out = []
    for p in sorted(ROOT.rglob("*")):
        if p.is_dir() or any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        rel = p.relative_to(ROOT).as_posix()
        out.append({"path": rel, "text": p.read_text(encoding="utf-8", errors="ignore")})
    return out

files = tree()
DATA = json.dumps(files, ensure_ascii=False)
PAGE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>器物造像 · 项目索引</title>
<style>
:root{--bg:#EFE8DA;--ink:#2b2b2b;--red:#a33;--line:#bbb}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font-family:"Songti SC","STSong",serif;display:flex;min-height:100vh}
nav{width:260px;border-right:1px solid var(--line);padding:16px;position:sticky;top:0;height:100vh;overflow:auto}
nav h1{font-size:18px;margin:0 0 12px}nav input{width:100%;padding:6px;margin-bottom:8px}
nav li{list-style:none;font-size:13px;padding:3px 0;cursor:pointer;color:#444}
nav li:hover{color:var(--red)}main{flex:1;padding:24px;max-width:900px}
pre{white-space:pre-wrap;font-family:ui-monospace,monospace;font-size:13px;line-height:1.6}
h2{border-bottom:1px solid var(--red);padding-bottom:4px}
</style></head><body>
<nav><h1>器物造像</h1><input id="q" placeholder="筛选文件…"><ul id="list"></ul></nav>
<main id="view"><h2>README</h2><div id="readme"></div></main>
<script>
const FILES=__DATA__;
const list=document.getElementById('list'),view=document.getElementById('view');
function render(items){list.innerHTML='';items.forEach(f=>{const li=document.createElement('li');
li.textContent=f.path;li.onclick=()=>{view.innerHTML='<h2>'+f.path+'</h2><pre>'+
document.createTextNode(f.text).textContent.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</pre>';};list.appendChild(li);});}
document.getElementById('q').oninput=e=>{const k=e.target.value;render(FILES.filter(f=>f.path.includes(k)));};
render(FILES);
document.getElementById('readme').innerHTML='<pre>'+FILES.find(f=>f.path==='README.md').text.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</pre>';
</script></body></html>"""
out = ROOT / "index.html"
out.write_text(PAGE.replace("__DATA__", DATA), encoding="utf-8")
print("wrote", out)
