# -*- coding: utf-8 -*-
"""万有灵助 v2.3.0 · 顶级技术栈解读页生成器（单文件自包含、零外链）
复跑：python3 scripts/build_frontier_html.py
"""
import json, base64, io, re
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
E=ROOT/"projects/prajna-handle-teapot/model/frontier"
a=json.loads((E/"analysis.json").read_text(encoding="utf-8"))
rc=json.loads((ROOT/"runs/sdf_reverse_check.json").read_text(encoding="utf-8"))
def emb(path,width,q=84):
    im=Image.open(path).convert("RGB");w,h=im.size
    im=im.resize((width,round(h*width/w)),Image.LANCZOS)
    b=io.BytesIO();im.save(b,"JPEG",quality=q,optimize=True)
    return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()
imgs=[(emb(E/n,900),cap) for n,cap in [
 ("01_前沿軸測.png","SDF 隱式工程殼體 · 軸測（橢圓拱提梁，拱高管心 190）"),
 ("02_曲率偽彩.png","離散曲率偽彩 · 曲面質量"),
 ("03_壁厚熱圖.png","射線壁厚熱圖 · 計量檢測"),
 ("04_斑馬線.png","斑馬線 · 曲面連續性"),
 ("05_SDF切片.png","SDF 零水平集切片 · 根部開口與流道貫通"),
 ("06_專家指導_材質分區.png","專家指導 D-03 · 材質分區（瓷胎 / 蓋 / 黑鐵提梁 / 藤編銘牌）")]]
gallery="".join(f'<figure><img src="{u}" alt="{c}"><figcaption>{c}</figcaption></figure>' for u,c in imgs)
vm=json.loads((E/"viewer_compact.json").read_text(encoding="utf-8"))
mesh=json.dumps(vm,separators=(",",":"))
T=a["topology"];M=a["mass_properties"];TH=a["thickness_raycast"];CER=TH["ceramic_only"]
doc=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>般若自在燒壺 · 世界頂級技術棧 | 萬有靈助 v2.3.0</title><style>
:root{{--ink:#2a2622;--paper:#f6f1e7;--line:#ded3bf;--gold:#a8802f;--red:#9c3a2e;--dim:#7a6f5c}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:"Noto Serif SC","Songti SC",serif;line-height:1.85}}
.wrap{{max-width:940px;margin:0 auto;padding:26px 16px 50px}}
h1{{font-size:22px;letter-spacing:3px;margin:0 0 4px}}.sub{{color:var(--dim);font-size:12px;margin-bottom:20px}}
img{{width:100%;display:block;border:1px solid var(--line);border-radius:6px;background:#fffdf8}}
.sec{{margin:26px 0 0}}h2{{font-size:16px;letter-spacing:1px;margin:0 0 10px;padding-left:10px;border-left:4px solid var(--gold)}}
.ok{{border-left:4px solid var(--gold);background:#fffdf8;padding:10px 14px;font-size:13px}}
.note{{border-left:4px solid var(--red);background:#f4ede0;padding:10px 14px;font-size:13px;border-radius:0 6px 6px 0}}
code{{background:#efe8d8;padding:1px 5px;border-radius:3px;font-size:12px}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px}}th,td{{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}th{{background:#efe8d8}}
figure{{margin:0 0 16px}}figcaption{{font-size:12px;color:var(--dim);margin-top:5px}}
.kpi{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:10px}}
.k{{background:#fffdf8;border:1px solid var(--line);border-radius:8px;padding:10px;text-align:center}}
.k b{{display:block;font-size:19px;color:var(--gold)}}.k span{{font-size:11px;color:var(--dim)}}
canvas{{width:100%;height:420px;background:#fffdf8;border:1px solid var(--line);border-radius:8px;touch-action:none}}
.hint{{font-size:12px;color:var(--dim);text-align:center;margin-top:6px}}
footer{{text-align:center;color:var(--dim);font-size:11px;margin-top:30px;border-top:1px solid var(--line);padding-top:14px}}
@media(max-width:640px){{.kpi{{grid-template-columns:1fr 1fr}}}}
</style></head><body><div class="wrap">
<h1>般若自在燒壺 · 世界頂級技術棧</h1>
<div class="sub">萬有靈助 · 器物造像 v2.3.0 · 單文件自包含 · 無外鏈</div>
<div class="ok"><b>這輪不省事</b>：經典地基（B-rep/CSG、Euler 流形、體積分、射線壁厚、斑馬線、拔模與收縮補償）
與前沿工具（SDF 隱式場、Marching Cubes、水平集平滑融合、梯度法線、自動分件、有限差分敏感性、偽彩工程分析）
<b>全部跑通並落盤</b>。14 步流水線 {a['elapsed_sec']} 秒可複跑；v2.3.0 新增<b>場→等值面→投影端到端反算門 {rc['passed']}/{rc['total']} 全過</b>。</div>

<div class="sec"><h2>關鍵數值（機器可複測）</h2><div class="kpi">
<div class="k"><b>{T['V']:,}</b><span>頂點 V</span></div><div class="k"><b>{T['F']:,}</b><span>三角面 F</span></div>
<div class="k"><b>{T['nonmanifold_edges']}</b><span>非流形邊</span></div><div class="k"><b>{T['boundary_edges']}</b><span>邊界邊（watertight）</span></div>
<div class="k"><b>{T['euler_chi']}</b><span>Euler χ</span></div><div class="k"><b>{M['volume_mm3']/1000:.1f}</b><span>體積 cm³</span></div>
<div class="k"><b>{CER['mean']:.2f}</b><span>瓷胎壁厚均值</span></div><div class="k"><b>{rc['passed']}/{rc['total']}</b><span>端到端反算門</span></div></div></div>

<div class="sec"><h2>交互線框查看器（拖曳旋轉，純自寫無外鏈）</h2>
<canvas id="cv"></canvas><div class="hint">拖曳旋轉 · 資料為降採樣線框（{len(vm['f'])} 面）</div></div>

<div class="sec"><h2>六張工程分析圖</h2>{gallery}</div>

<div class="sec"><h2>六大身份錨 × 可執行檢驗</h2>
<div class="note" style="margin-bottom:8px">身份是<b>方法學錨點</b>，不是真人專家署名、不代表機構背書或工坊接單。
「頂級」的定義：每個身份都綁定一條跑得通、結果可查的檢驗。</div>
<table><tr><th>身份錨</th><th>綁定的檢驗</th></tr>
<tr><td>計算幾何學家</td><td>SDF 梯度法線、winding 統一、Euler-Poincaré 判據、零水平集殘差</td></tr>
<tr><td>CAD 內核工程師</td><td>頂點焊接、碎片清理、連通分量自動分件、watertight 判定</td></tr>
<tr><td>CAE / 結構分析師</td><td>符號體積分體積/質心/慣性、有限差分敏感性</td></tr>
<tr><td>陶瓷工藝美術師</td><td>射線壁厚（瓷胎口徑）、根部 smin 融合、UNSET 紀律</td></tr>
<tr><td>工業設計 / 曲面質量</td><td>離散曲率偽彩、斑馬線連續性</td></tr>
<tr><td>計量檢測工程師</td><td>零水平集切片、全域/瓷胎雙口徑、三格式可解析、<b>正交投影場反算</b></td></tr></table></div>

<div class="sec"><h2>端到端反算門（v2.3.0）</h2><p style="font-size:13px">
三條獨立路徑交叉：<b>A</b> 場 → 沿軸 min 的正交投影場 → <code>find_contours</code> 零水平集 → 三視包圍盒；
<b>B</b> 場 → Marching Cubes → 頂點正交投影 → 三視包圍盒；<b>C</b> 文字層 <code>dna.json / assumptions.json / glb extras</code> 的數值預期。
A≈B 證明「場→等值面→投影」無漂移；C≈A/B 證明文字層與幾何層無矛盾。</p>
<p style="font-size:13px;color:var(--dim)">實跑：投影場 x 跨 {rc['A_projection_field']['top']['a0'][1]-rc['A_projection_field']['top']['a0'][0]:.2f} vs 網格 {rc['B_marching_cubes']['x'][1]-rc['B_marching_cubes']['x'][0]:.2f}；
z 跨 {rc['A_projection_field']['front']['a1'][1]-rc['A_projection_field']['front']['a1'][0]:.2f} vs {rc['B_marching_cubes']['z'][1]-rc['B_marching_cubes']['z'][0]:.2f}；
零水平集殘差 p95 = {rc['zero_levelset_residual']['p95_abs']:.4f}。</p></div>

<div class="sec"><h2>誠實邊界（不因「頂級」放寬）</h2>
<div class="note">所有壁厚／R 角／間隙／拔模為<b>顯式設計假設</b>；收縮率、泥料釉料、燒成曲線、公差一律 <code>UNSET</code> 未填。
收縮補償與拔模的<b>技術實作已完成</b>，但收縮率數值不編造。
高 genus 來自提梁／掛耳／藤編／銘牌融合成一體，是真實拓撲結果，但不是模具分件方案。
銘牌為薄片示意且軸測下不明顯；藤編環紋為半徑調制近似，頻率受採樣定理約束。<br><br>
<b>非經工藝確認的生產模型，不可直接加工、注漿或燒成。</b></div></div>
<footer>萬有靈助 · 器物造像 v2.3.0 · 顯式設計假設 · 非生產模型</footer>
</div>
<script>
const M={mesh};
const cv=document.getElementById('cv'),cx=cv.getContext('2d');
let W,H,ay=-0.55,ax=0.42,zoom=1,drag=false,px=0,py=0;
function size(){{W=cv.width=cv.clientWidth*devicePixelRatio;H=cv.height=cv.clientHeight*devicePixelRatio;}}
function draw(){{
 cx.clearRect(0,0,W,H);cx.fillStyle='#fffdf8';cx.fillRect(0,0,W,H);
 const ca=Math.cos(ay),sa=Math.sin(ay),cb=Math.cos(ax),sb=Math.sin(ax);
 const V=M.v.map(p=>{{let x=p[0],y=p[1],z=p[2]-70;
   let X=x*ca-y*sa,Y=x*sa+y*ca;let Y2=Y*cb-z*sb,Z=Y*sb+z*cb;return [X,Y2,Z];}});
 let mn=[1e9,1e9],mx=[-1e9,-1e9];V.forEach(p=>{{mn[0]=Math.min(mn[0],p[0]);mn[1]=Math.min(mn[1],p[1]);mx[0]=Math.max(mx[0],p[0]);mx[1]=Math.max(mx[1],p[1]);}});
 const s=Math.min(W*.8/(mx[0]-mn[0]),H*.8/(mx[1]-mn[1]))*zoom*devicePixelRatio;
 const ox=W/2-(mn[0]+mx[0])/2*s,oy=H/2+(mn[1]+mx[1])/2*s;
 cx.strokeStyle='rgba(120,110,95,.42)';cx.lineWidth=Math.max(.6,.7*devicePixelRatio);cx.beginPath();
 for(const f of M.f){{
   const a=V[f[0]],b=V[f[1]],c=V[f[2]],d=V[f[0]];
   cx.moveTo(ox+a[0]*s,oy-a[1]*s);cx.lineTo(ox+b[0]*s,oy-b[1]*s);cx.lineTo(ox+c[0]*s,oy-c[1]*s);cx.lineTo(ox+d[0]*s,oy-d[1]*s);
 }} cx.stroke();
}}
cv.addEventListener('pointerdown',e=>{{drag=true;px=e.clientX;py=e.clientY;cv.setPointerCapture(e.pointerId);}});
cv.addEventListener('pointermove',e=>{{if(!drag)return;ay+=(e.clientX-px)*.008;ax+=(e.clientY-py)*.006;px=e.clientX;py=e.clientY;draw();}});
cv.addEventListener('pointerup',()=>drag=false);cv.addEventListener('pointercancel',()=>drag=false);
cv.addEventListener('wheel',e=>{{e.preventDefault();zoom=Math.max(.4,Math.min(3,zoom*(e.deltaY>0?.92:1.08)));draw();}},{{passive:false}});
window.addEventListener('resize',()=>{{size();draw();}});size();draw();
</script></body></html>"""
(E/"頂級技術棧解讀.html").write_text(doc,encoding="utf-8")
print("html KB",round(len(doc)/1024),"external",re.findall(r'(?:src|href)="(?!data:|#)[^"]+"',doc))
