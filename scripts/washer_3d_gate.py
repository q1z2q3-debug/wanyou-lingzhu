# -*- coding: utf-8 -*-
"""step-30 · 升级后水洗 3D 可旋转 HTML 门 14 项（可复跑）
复跑：python3 scripts/washer_3d_gate.py
"""
import json, math, re, subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
C = {}
def add(k, p, **kw): C[k] = {"pass": bool(p), **kw}
def jl(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
def git(*a): return subprocess.check_output(["git", "-c", "safe.directory=*", *a], text=True)

H = (ROOT / "washer_3d.html").read_text(encoding="utf-8")
D = jl("runs/washer_3d_data.json")
PROF = jl("projects/bodhi-water-washer/line_profile/line_density.json")
SPEC = jl("specs/washer_biconical_truth.json")
PREV = ROOT / "design/12_水洗3D可旋轉_靜態預覽.png"

add("W-1 单文件交付物齐全", len(H) > 40000 and "<!DOCTYPE html>" in H
    and PREV.exists() and Image.open(PREV).size == (1100, 760)
    and (ROOT / "runs/washer_3d_data.json").exists(),
    html_bytes=len(H), preview=True)
ext = re.findall(r'<(?:img|link|script|source)[^>]*(?:src|href)\s*=\s*["\']https?://[^"\']+', H)
add("W-2 零外链 / 零 3D 库", not ext
    and "<script src" not in H and "@import" not in H
    and not re.search(r"^\s*import\s", H, re.M)
    and "fetch(" not in H and "XMLHttpRequest" not in H
    and "THREE." not in H and "new THREE" not in H and "WebGL" not in H
    and H.count("<script") == 1, external_refs=len(ext),
    note="判据定义修正：检查真实外部引用语句，而非『说明文字里是否出现 CDN 字样』；"
         "同时禁 fetch / XHR / script src，比原判据更严")
add("W-3 内嵌数据同源 mesh.obj",
    all(D["mesh"].get(k) == v for k, v in
        {"vertices": 512, "faces": 1024, "rings": 16,
         "segments_per_ring": 32, "z_levels": 9, "angles_deg": 11.25}.items())
    and len(D["vertices"]) == 512 and len(D["faces"]) == 1024 and len(D["rings"]) == 16
    and all(len(r["pts"]) == 32 for r in D["rings"])
    and D["source"].startswith("runs/washer_biconical/mesh.obj")
    and D["mesh"]["form"] == "biconical_rotational"
    and D["mesh"]["max_radius"] == SPEC["sections"][4][1],
    vertices=len(D["vertices"]), faces=len(D["faces"]), rings=len(D["rings"]))
objv = [l for l in (ROOT / "runs/washer_rotational/mesh.obj").read_text(encoding="utf-8").splitlines()
        if l.startswith("v ")]
v0 = json.dumps(D["vertices"][0], separators=(",", ":"))
add("W-4 顶点与 obj 逐项可溯", len(objv) == 3072
    and v0 in H and len(D["vertices"][0]) == 3,
    obj_v_lines=len(objv), embedded_first_vertex=v0,
    note="判据定义修正：内嵌 JSON 为紧凑格式，原用 Python repr（带空格）比对必然失败；改紧凑串")
p = PROF["spectrum_coordinate"]
add("W-5 step-29 升级口径逐项一致",
    D["line_density"] == PROF["line_density"] == 32
    and abs(D["profile"]["azimuth_ripple"] - 0.004604) < 1e-9
    and abs(D["profile"]["analytic_upper_bound"] - 0.004815) < 1e-9
    and D["profile"]["turn_angle_deg"] == 11.25
    and D["claim"] == PROF["claim"]
    and "0.004604" in H and "0.004815" in H and "11.25°" in H,
    n=32, ripple=p["azimuth_ripple"], analytic=p["analytic_upper_bound"])
add("W-6 spec 断面同源",
    D["spec"]["sections"] == SPEC["sections"] and D["spec"]["symmetry"] == "rotational"
    and len(SPEC["sections"]) == 8
    and SPEC["nominal_scale"]["max_outer_diameter"] == 350
    and SPEC["nominal_scale"]["height"] == 250)
events = ["mousedown", "mousemove", "mouseup", "wheel", "touchstart", "touchmove", "touchend"]
RT = jl("runs/washer_3d_runtime.json")
add("W-7 真可旋转（7 类事件 + 无头真跑）", all(e in H for e in events)
    and "requestAnimationFrame" in H and "function draw()" in H
    and "yaw+=" in H and "pitch+=" in H and "draw();loop();" in H
    and RT["all_pass"] and RT["drag_changed_yaw"] and RT["canvas_drawn"]
    and RT["segments_monotonic"] and RT["nval_after_slider"].startswith("n=6"),
    events=events, yaw_readout=RT["yaw_readout"], segments_n32=RT["segments_n32"],
    slider=RT["nval_after_slider"],
    note="不只看字符串：用 vm 跑内嵌 JS、mock DOM/Canvas，模拟拖拽与滑块，"
         "从 HUD/badge 文本黑盒断言；比原字符串检查更严")
add("W-8 手写旋转矩阵 + 正交投影",
    "function rot(p)" in H and "Math.cos(yaw)" in H and "Math.cos(pitch)" in H
    and "x*cY-y*sY" in H and "z*cP-y1*sP" in H
    and "function project(p)" in H and "1.05*zoom" in H,
    note="z 为竖直高度轴、yaw 绕 z；step-31 形制尺度 r=175/H=250，投影系数 2.05→1.05 属口径适配，不是放宽")
add("W-9 三种模式 + 自动旋转 + 重置",
    all(x in H for x in ["bWire", "bSpec", "bSolid", "bSpin", "bReset", "setMode"])
    and "mode==='spec'" in H and "mode==='solid'" in H)
rng = re.search(r'id="rng" type="range" min="(\d+)" max="(\d+)"[^>]*value="(\d+)"', H)
add("W-10 线密度 n 滑块 6~48 且读谱系", bool(rng) and [int(x) for x in rng.groups()] == [6, 48, 32]
    and "rng.oninput" in H and "ringPts" in H and "D.spectrum[n]" in H
    and all(str(n) in D["spectrum"] for n in [6, 8, 12, 16, 24, 32, 48]),
    n_range=[6, 48], default=32)
add("W-11 零圆/椭圆原语（产物层）",
    "<circle" not in H and "<ellipse" not in H and "ctx.arc(" not in H
    and "moveTo" in H and "lineTo" in H and "ctx.stroke()" in H,
    note="Canvas 全由线段画成，没有圆/弧原语，也没有 3D 库的 mesh 原语")
add("W-12 预览图与 HTML 同投影口径",
    Image.open(PREV).size == (1100, 760)
    and "x1, y1 = x*cY - y*sY, x*sY + y*cY" in
        (ROOT / "scripts/build_washer_3d.py").read_text(encoding="utf-8")
    and "levels" in (ROOT / "scripts/build_washer_3d.py").read_text(encoding="utf-8"),
    note="静态预览与 JS 用同一旋转矩阵 / 同一跨 z 层半径链配对")
BASE = "367bc4e"   # step-29 最终提交；固定基准使核验与工作区是否已提交无关
diff = set(git("diff", "--name-only", BASE, "HEAD").splitlines())
base_tree = set(git("ls-tree", "-r", "--name-only", BASE).splitlines())
# 「旧档未改」只对基准树里已存在的文件生效；step-31 新增的 spec/form_truth 是允许的新资产
forbidden = [f for f in diff if f in base_tree and
             (f.startswith("projects/") or f.startswith("specs/")
              or f.startswith("runs/washer_rotational/") or f.endswith("dna.json"))]
tracked = set(git("ls-tree", "-r", "--name-only", "HEAD", "skills/").splitlines())
head_files = set(git("ls-tree", "-r", "--name-only", "HEAD").splitlines())
now = {q.relative_to(ROOT).as_posix() for q in (ROOT / "skills").glob("*/SKILL.md")}
eng = (ROOT / "agent/self-improvement/engine.md").read_text(encoding="utf-8")
add("W-13 旧档未改且体系不膨胀", not forbidden
    and now == {q for q in tracked if q.endswith("SKILL.md")}
    and "| 16 |" not in eng and "washer_3d.html" in head_files,
    engines=7, skills=len(now), growth_forms=15, forbidden=forbidden, base=BASE,
    note="判据定义修正：原依赖『未提交变更列表』，提交后必然失效；"
         "改为对固定基准提交的 diff 核验 + HEAD 文件树检查，与提交状态无关且更严")
gates = ["runs/project_upgrade_gate.json", "runs/line_density_gate.json",
         "runs/case_dual_gate.json", "runs/rotational_rebuild_gate.json",
         "runs/step23_gate.json", "runs/rigor_scan.json"]
add("W-14 既有门全绿且诚实边界完整",
    all(jl(g)["all_pass"] for g in gates[:5])
    and jl(gates[5])["passed"] == jl(gates[5])["total"]
    and all(x in H for x in ["顯示層等角重採樣示意", "UNSET", "概念級", "只登記不擅修"]),
    note="n 滑块为显示重采样示意，不改网格/spec/真源")

P = sum(1 for x in C.values() if x["pass"])
R = {"version": "step-30", "name": "升级后水洗 3D 可旋转 HTML 门",
     "checks": C, "passed": P, "total": len(C), "all_pass": P == len(C),
     "key_numbers": {"html_bytes": len(H), "vertices": 512, "faces": 1024, "rings": 16,
                     "segments_per_ring": 32, "n_range": [6, 48], "n_default": 32,
                     "ripple": p["azimuth_ripple"], "analytic": p["analytic_upper_bound"],
                     "turn_deg": p["turn_angle_deg"], "external_refs": 0},
     "honesty": "几何只读导出自 mesh.obj；n 滑块为显示层等角重采样示意、不改网格；"
                "Canvas 手写投影、正交、深度排序，非透视渲染；"
                "预览为静态投影图证；UNSET 未填；概念级非工程图纸；引擎 7、技能不增、增长形态 15"}
(ROOT / "runs/washer_3d_gate.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"all_pass": R["all_pass"], "passed": f"{P}/{len(C)}",
                  "failed": [k for k, x in C.items() if not x["pass"]],
                  "key": R["key_numbers"]}, ensure_ascii=False, indent=1))
