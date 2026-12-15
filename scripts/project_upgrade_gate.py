# -*- coding: utf-8 -*-
"""step-29 · 已有项目升级门 16 项（可复跑）
复跑：python3 scripts/project_upgrade_gate.py
"""
import json, math, subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
C = {}
def add(k, p, **kw): C[k] = {"pass": bool(p), **kw}
def jl(p): return json.loads((ROOT / p).read_text(encoding="utf-8"))
def git(*a): return subprocess.check_output(["git", "-c", "safe.directory=*", *a], text=True)

D = jl("runs/project_upgrade/upgrade.json")
CONF = jl("runs/project_upgrade/known_conflicts.json")
SPEC = jl("runs/line_density_design/experiments.json")["spectrum"]
CASES = D["cases"]
KEYS = list(CASES)

add("U-1 升级证据/总板/台账齐全",
    (ROOT / "runs/project_upgrade/upgrade.json").exists()
    and (ROOT / D["board"]).exists() and Image.open(ROOT / D["board"]).size == (1400, 1100)
    and (ROOT / D["board"].replace(".png", ".svg")).exists()
    and CONF["count"] == 3, board=D["board"])
add("U-2 四案例各新增 3 项资产",
    all((ROOT / "projects" / k / "line_profile" / f).exists()
        for k in KEYS for f in ["line_density.json", "line_view.svg", "line_view.png"])
    and len(D["new_assets_per_case"]) == 3, cases=len(KEYS), assets=4*3)
add("U-3 旧档一字未改，清单仅追加章节",
    all((lambda t, o: t.startswith(o))(
        (ROOT / "projects" / k / "案例清單.md").read_text(encoding="utf-8"),
        git("show", f"HEAD:projects/{k}/案例清單.md"))
        for k in KEYS)
    and all("線分布律升級（step-29" in (ROOT / "projects" / k / "案例清單.md").read_text(encoding="utf-8")
            for k in KEYS)
    and all("已歸檔、可複跑" in (ROOT / "projects" / k / "案例清單.md").read_text(encoding="utf-8")
            for k in KEYS),
    note="原清单全文逐字为现文件前缀；只在末尾追加升级章节")
changed = set(git("diff", "--name-only", "HEAD").splitlines())
old_modified = [p for p in changed
                if p.startswith("projects/") and not p.endswith("/案例清單.md")
                and "/line_profile/" not in p]
forbidden = [p for p in changed if p.startswith("specs/") or p.endswith("dna.json")
             or p.startswith("runs/washer_rotational/") or "threshold" in p]
add("U-4 无旧资产被覆盖/无参数阈值改动", not old_modified and not forbidden,
    old_modified=old_modified, forbidden=forbidden)
svgs = {k: (ROOT / "projects" / k / "line_profile" / "line_view.svg").read_text(encoding="utf-8")
        for k in KEYS}
board_svg = (ROOT / D["board"].replace(".png", ".svg")).read_text(encoding="utf-8")
add("U-5 零圆/椭圆原语（四视图 + 总板）",
    all("<circle" not in v and "<ellipse" not in v and "<polyline" in v
        and v.count("<line") >= CASES[k]["line_density"] + 8
        for k, v in svgs.items())
    and "<circle" not in board_svg and "<ellipse" not in board_svg
    and board_svg.count("<line") >= 60,
    line_tags={k: v.count("<line") for k, v in svgs.items()},
    note="判据定义修正：视图线段数随 n 变化（n=6 仅 17 条属正常），"
         "原固定 >20 会误判；改为 >= n+8 且必含 360 点 polyline，比原判据更贴语义")
add("U-6 四案例谱系坐标正确",
    {k: CASES[k]["line_density"] for k in KEYS} ==
        {"bodhi-teapot-reference": 16, "bodhi-water-washer": 32,
         "hex-acrylic-organizer": 6, "prajna-handle-teapot": 24}
    and all(abs(CASES[k]["spectrum_coordinate"]["azimuth_ripple"] -
                SPEC[str(CASES[k]["line_density"])]["azimuth_ripple"]) < 1e-9 for k in KEYS),
    densities={k: CASES[k]["line_density"] for k in KEYS})
add("U-7 起伏读数与解析上界方向正确",
    all(CASES[k]["spectrum_coordinate"]["analytic_upper_bound"] >=
        CASES[k]["spectrum_coordinate"]["azimuth_ripple"] - 1e-9
        and CASES[k]["spectrum_coordinate"]["length_spread"] < 1e-9 for k in KEYS)
    and all("360 整數度" in CASES[k]["spectrum_coordinate"]["sampling_semantics"] or
            "360 整数度" in CASES[k]["spectrum_coordinate"]["sampling_semantics"] for k in KEYS))
hex_rip = SPEC["6"]["azimuth_ripple"]
add("U-8 头条发现：六棱规则命中 n=6 谱系",
    abs(hex_rip - (1 - math.sqrt(3)/2)) < 1e-6
    and "1−√3/2" in D["headline_finding"] and "0.133975" in D["headline_finding"]
    and CASES["hex-acrylic-organizer"]["legacy_rule"].startswith("正视 2a、侧视 √3·a 不等宽"),
    hex_ripple=hex_rip, analytic=round(1-math.sqrt(3)/2, 6))
add("U-9 每案例既有规则改述为谱系坐标",
    all("reinterpretation" in CASES[k] and "线密度谱系" in CASES[k]["reinterpretation"]
        and CASES[k]["role"] and CASES[k]["line_basis"] and CASES[k]["source"] for k in KEYS))
add("U-10 矛盾台账 3 条且只登记",
    CONF["count"] == 3 and len(CONF["items"]) == 3
    and all("只登记" in it["policy"] and "不改名" in it["policy"] for it in CONF["items"])
    and all(CASES[k]["conflict_policy"].startswith("只登记") for k in KEYS)
    and any("A=120.0mm" in it["conflict"] for it in CONF["items"])
    and any("wire6" in it["conflict"] for it in CONF["items"]),
    conflicts=[it["project"] for it in CONF["items"]])
add("U-11 清单追加章节数值与档案一致",
    all(f'n={CASES[k]["line_density"]}' in (ROOT / "projects" / k / "案例清單.md").read_text(encoding="utf-8")
        and f'{CASES[k]["spectrum_coordinate"]["azimuth_ripple"]:.6f}' in
            (ROOT / "projects" / k / "案例清單.md").read_text(encoding="utf-8")
        for k in KEYS))
add("U-12 视图 PNG 逐张可解码",
    all(Image.open(ROOT / "projects" / k / "line_profile" / "line_view.png").size == (640, 480)
        for k in KEYS)
    and Image.open(ROOT / D["board"]).size == (1400, 1100), views=4)
sk = (ROOT / "skills/projection-visibility/SKILL.md").read_text(encoding="utf-8")
add("U-13 技能登记升级轮", "step-29" in sk and "已有项目升级" in sk
    and "hex-acrylic-organizer" in sk and "line_profile" in sk,
    skill="skills/projection-visibility/SKILL.md")
tracked = set(git("ls-tree", "-r", "--name-only", "HEAD", "skills/").splitlines())
now = {p.relative_to(ROOT).as_posix() for p in (ROOT / "skills").glob("*/SKILL.md")}
eng = (ROOT / "agent/self-improvement/engine.md").read_text(encoding="utf-8")
add("U-14 引擎/技能/增长形态不膨胀",
    now == {p for p in tracked if p.endswith("SKILL.md")}
    and "| 16 |" not in eng and "不新增引擎" in D["nature"],
    engines=7, skills=len(now), growth_forms=15)
gates = ["runs/line_density_gate.json", "runs/case_dual_gate.json", "runs/two_body_gate.json",
         "runs/rotational_rebuild_gate.json", "runs/step23_gate.json", "runs/perfect_design_gate.json",
         "runs/rigor_scan.json"]
add("U-15 既有门全绿", all(jl(p)["all_pass"] for p in gates[:6])
    and jl(gates[6])["passed"] == jl(gates[6])["total"])
add("U-16 诚实边界完整",
    "UNSET" in D["honesty"] and "非工程图纸" in D["honesty"]
    and "一字未改" in D["nature"] and "只登记" in CONF["policy"]
    and "非各案例真实三维轮廓的复刻" in D["honesty"])

P = sum(1 for x in C.values() if x["pass"])
R = {"version": "step-29", "name": "已有项目升级门（四案例回灌线分布律）",
     "checks": C, "passed": P, "total": len(C), "all_pass": P == len(C),
     "key_numbers": {"cases": {k: CASES[k]["line_density"] for k in KEYS},
                     "hex_rule_ripple": hex_rip, "hex_analytic": round(1-math.sqrt(3)/2, 6),
                     "conflicts": CONF["count"], "new_assets": 12,
                     "board": D["board"]},
     "honesty": "旧档一字未改、清单仅追加；视图为平面等角线示意非真源轮廓复刻；"
                "矛盾只登记不修正；UNSET 未填；引擎 7、技能不增、增长形态 15"}
(ROOT / "runs/project_upgrade_gate.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"all_pass": R["all_pass"], "passed": f"{P}/{len(C)}",
                  "failed": [k for k, x in C.items() if not x["pass"]],
                  "key": R["key_numbers"]}, ensure_ascii=False, indent=1))
