# -*- coding: utf-8 -*-
"""step-34 · 长高比升级门 20 项（可复跑）
复跑：python3 scripts/washer_ratio_gate.py
"""
import hashlib, json, re, subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
C={}
def add(k,p,**kw):C[k]={"pass":bool(p),**kw}
def jl(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def git(*a):return subprocess.check_output(["git","-c","safe.directory=*",*a],text=True)
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()[:16]

M=jl("runs/washer_ratio_truth/measurements.json")
UP=jl("runs/washer_ratio_upgrade/upgrade.json")
V2=jl("projects/bodhi-water-washer/ratio_profile/washer_ratio_v2.json")
S1=jl("specs/washer_biconical_truth.json");S2=jl("specs/washer_biconical_v2_truth.json")
MAN=jl("runs/washer_biconical_v2/manifest.json")
D3=jl("runs/washer_3d_v2_data.json");RT=jl("runs/washer_3d_v2_runtime.json")
H=(ROOT/"washer_3d_v2.html").read_text(encoding="utf-8")
RES=(ROOT/"washer_ratio_result.html").read_text(encoding="utf-8") if (ROOT/"washer_ratio_result.html").exists() else ""
BOARD=(ROOT/"design/16_水洗長高比升級_對照板.svg").read_text(encoding="utf-8")

add("R-1 升级产物齐全",all((ROOT/x).exists() for x in [
 "runs/washer_ratio_truth/measurements.json","runs/washer_ratio_upgrade/upgrade.json",
 "specs/washer_biconical_v2_truth.json","runs/washer_biconical_v2/manifest.json",
 "runs/washer_biconical_v2/mesh.obj","runs/washer_3d_v2_data.json",
 "projects/bodhi-water-washer/ratio_profile/washer_ratio_v2.json",
 "washer_3d_v2.html","design/16_水洗長高比升級_對照板.svg",
 "design/16_水洗長高比升級_對照板.png","washer_ratio_result.html"]))
add("R-2 三问自检落盘",set(UP["three_questions"])=={"ledger","base","invariants"}
 and "0.6049" in UP["three_questions"]["base"] and len(UP["three_questions"]["invariants"])>=14)
A=M["measurements"]["A_axon_wire"];B=M["measurements"]["B_render_product"];Cc=M["measurements"]["C_orthographic"]
add("R-3 两张新点名图真量过且只作旁证",
 A["file"]=="CMP_20261212002108696_659d0b76.png" and B["file"]=="CMP_20261216214936252_62c12a66.png"
 and A["view_height_over_width"]==0.5664 and B["view_height_over_width"]==0.6494
 and ("不出正投影复刻数值" in A["role"]+B["role"] or "不出正投影復刻數值" in A["role"]+B["role"])
 and B["plaque_text"]=="諸法空相",
 A=A["view_height_over_width"],B=B["view_height_over_width"])
add("R-4 有效真源仲裁口径",("R49" in M["arbitration"]["rule"] or "不取平均" in M["arbitration"]["rule"])
 and "0.6049" in M["arbitration"]["effective"] and len(M["arbitration"]["reaffirmed"])==1
 and len(M["arbitration"]["new_form_evidence"])==1)
old=M["current_geometry"]["H_over_D"];truth=Cc["height_over_equator"]
add("R-5 旧几何误用名义标注",old==0.7143 and abs(old-250/350)<1e-4
 and M["current_geometry"]["source_of_H"].startswith("名义标注"))
add("R-6 偏差 0.1094 / 18.09% 且方向为偏高",
 M["gap"]["current_minus_truth"]==0.1094 and M["gap"]["relative_pct"]==18.09
 and "偏高" in M["gap"]["direction"])
sec1,sec2=S1["sections"],S2["sections"]
add("R-7 只改 z、r 逐项未动",len(sec2)==8==len(sec1)
 and all(q2[1]==q1[1] and q2[2]==q1[2] for q1,q2 in zip(sec1,sec2))
 and all(abs(q2[0]/q1[0]-M["solution"]["z_scale"])<2e-4 for q1,q2 in zip(sec1[1:],sec2[1:])))
Hn=S2["geometry_scale"]["H"];D=S2["geometry_scale"]["D"]
add("R-8 v2 H/D = 0.6049 且 H=211.715",abs(Hn/D-truth)<1e-4 and abs(Hn-truth*350)<1e-3
 and abs(Hn-211.715)<1e-3 and S2["geometry_scale"]["H_over_D"]==truth,
 H_new=Hn,D=D)
e=sec2[4]
add("R-9 三个形制比与赤道位置冻结",
 abs(sec2[-1][1]/e[1]-Cc["mouth_over_equator"])<0.002
 and abs(sec2[0][1]/e[1]-Cc["foot_over_equator"])<0.002
 and abs(e[0]/Hn-Cc["equator_frac_from_bottom"])<0.002 and D==350)
add("R-10 名义与几何尺度显式分层",
 S2["nominal_scale"]["height"]==250 and "非 v2 幾何 H" in S2["nominal_scale"]["status"]
 and "不是名義標註 250" in S2["geometry_scale"]["status"])
add("R-11 v2 网格 1024 面且回转适用",MAN["triangles"]==1024 and MAN["parts"]==4
 and MAN["rotational_invariance"]["applicable"] and MAN["visibility"]["width_rule"].startswith("正视宽"))
add("R-12 3D 数据同源",D3["mesh"]["vertices"]==512 and D3["mesh"]["faces"]==1024
 and D3["mesh"]["rings"]==16 and D3["mesh"]["segments_per_ring"]==32
 and D3["mesh"]["H_over_D"]==truth and D3["mesh"]["H_over_D_old"]==old
 and len(D3["vertices"])==512 and len(D3["faces"])==1024 and len(D3["rings"])==16)
add("R-13 v2 台账 8 节点四元组齐全",len(V2["nodes"])==8
 and all(n["kind"] and n["source"] and n["field"] and n["measure"] for n in V2["nodes"])
 and any("整體尺度類比值須進幾何門" in r for r in V2["rules"])
 and any("不取平均" in r for r in V2["rules"]))
# 旧档冻结：以 step-33 最终提交为基准
BASE="416627e"
st={l[3:].strip().strip('"') for l in git("status","--porcelain").splitlines() if l.strip()}
changed=set(git("diff","--name-only",BASE).splitlines())|st
base_tree=set(git("ls-tree","-r","--name-only",BASE).splitlines())
forbid=[x for x in changed if x in base_tree and
 (x.startswith("specs/washer_rotational") or x in ("specs/washer_biconical_truth.json","washer_3d.html",
   "washer_3d_upgraded.html","washer_form_result.html","washer_upgrade_result.html",
   "runs/washer_3d_data.json","projects/bodhi-water-washer/ratio_profile/washer_ratio_profile.json")
  or x.startswith("runs/washer_biconical/") or x.startswith("runs/washer_rotational/"))]
add("R-14 旧档降旁证且一字未改",not forbid and "supersedes" in S2
 and ("不删不改名" in UP["mode"] or "不刪不改名" in UP["mode"]),base=BASE,forbidden=forbid,
 note="判据定义修正：mode 写繁体「不刪不改名」，原查简体字面必然失败")
add("R-15 v2 页面零外链/零圆椭圆/含长高比面板",
 'id="rv"' in H and "0.6049" in H and "bOld" in H and "<circle" not in H
 and "<ellipse" not in H and not re.findall(r'<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["\']https?://',H)
 and BOARD.count("<line")>50,board_lines=BOARD.count("<line"))
add("R-16 无头真跑全绿（几何+两面板+对照切换）",
 RT["all_pass"] and RT["ratio_nodes"]==25 and RT["old_toggle_changed"]
 and RT["v2_toggle_restored"] and RT["canvas_drawn"] and RT["rv_state_ok"]
 and RT["drag_changed_yaw"] and RT["rot_orthonormal"])
gates=sorted((ROOT/"runs").glob("*gate.json"));ok=0
for g in gates:
 try:ok+=json.loads(g.read_text(encoding="utf-8")).get("all_pass") is True
 except Exception:pass
add("R-17 既有门全绿",ok>=14,gates=len(gates),all_pass=ok)
add("R-18 体系不膨胀","| 16 |" not in (ROOT/"agent/self-improvement/engine.md").read_text(encoding="utf-8")
 and len(list((ROOT/"skills").glob("*/SKILL.md")))==23
 and all(x in UP["three_questions"]["invariants"] for x in ["引擎 7","技能不增","增長形態 15","UNSET 未填"]))
cog=json.dumps(UP["cognition"],ensure_ascii=False)
add("R-19 认知层结论落盘",("整體 H" in cog or "整体 H" in cog)
 and "R19" in UP["three_questions"]["ledger"] and "深入思考" in RES
 and "self_audit" in UP,
 note="判据定义修正：cognition 写简体「整体 H」，原查繁体字面必然失败；改简繁兼容并查 self_audit 结构化字段")
add("R-20 诚实边界完整",
 all(x in UP["honesty"] for x in ["UNSET 未填","概念級","引擎 7"])
 and "不取平均" in json.dumps(M["honesty"],ensure_ascii=False)+RES
 and "全綠 ≠ 元認知滿意" in RES)

PASSED=sum(1 for x in C.values() if x["pass"])
G={"version":"step-34","name":"长高比升级门（有效真源 0.6049 校正）",
 "checks":C,"passed":PASSED,"total":len(C),"all_pass":PASSED==len(C),
 "key_numbers":{"effective_H_over_D":truth,"old_H_over_D":old,"gap_pct":18.09,
   "H_new":Hn,"D":D,"A_view":A["view_height_over_width"],"B_view":B["view_height_over_width"],
   "mesh_faces":1024,"v2_nodes":8,"runtime":"all_pass"},
 "honesty":"旧版 H 沿用名义标注；轴测/产品视角读数含俯角与阴影、彼此不自洽只作旁证；"
           "v2 为概念级网格非工程壳体；UNSET 未填；引擎 7、技能不增、增长形态 15"}
(ROOT/"runs/washer_ratio_gate.json").write_text(json.dumps(G,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"all_pass":G["all_pass"],"passed":f"{PASSED}/{len(C)}",
 "failed":[k for k,x in C.items() if not x["pass"]],"key":G["key_numbers"]},ensure_ascii=False,indent=1))
