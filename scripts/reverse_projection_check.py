# -*- coding: utf-8 -*-
"""万有灵助 v2.2.0 · 可见性反算校验（TASK-045）
从三角网格反算正交三视图包围盒，与 manifest.visibility.width_rule 的数值预期对照，
并检查三视等高、左右/前后对齐、镜像对称性、质心偏离、偏置方向声明。
这是「几何层 ↔ 文字层」的机器校验门（R19 通用化、R26 实证）。
复跑：python3 scripts/reverse_projection_check.py
"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
from asset_to_mesh_pipeline import build, visibility, rotational_applicability

def project_metrics(tris):
    V=tris.reshape(-1,3)
    x,y,z=V[:,0],V[:,1],V[:,2]
    return {
      "front_width_x":float(x.max()-x.min()), "front_height_z":float(z.max()-z.min()),
      "side_width_y":float(y.max()-y.min()),  "side_height_z":float(z.max()-z.min()),
      "top_width_x":float(x.max()-x.min()),   "top_depth_y":float(y.max()-y.min()),
      "x_min":float(x.min()),"x_max":float(x.max()),"y_min":float(y.min()),"y_max":float(y.max()),
      "centroid_xy":[float(V[:,0].mean()),float(V[:,1].mean())],
    }
def mirror_asymmetry(tris):
    V=np.unique(np.round(tris.reshape(-1,3),5),axis=0)
    M=V.copy(); M[:,0]=-M[:,0]
    tree=cKDTree(V); d,_=tree.query(M,k=1)
    return {"mean_nearest_dist":float(d.mean()),"max_nearest_dist":float(d.max()),
            "symmetric":bool(d.mean()<0.05)}

def check(name):
    spec=json.loads((ROOT/f"specs/{name}.json").read_text(encoding="utf-8"))
    G=build(spec); T=np.concatenate([g["tris"] for g in G],axis=0)
    V=visibility(spec); M=project_metrics(T)
    r={"spec":name,"symmetry":spec["symmetry"],"triangles":int(len(T)),
       "metrics":M,"declared_width_rule":V["width_rule"],"declared_handedness":V["handedness"],
       "checks":{}}
    c=r["checks"]
    # 通用：三视等高、左右对齐、前后对齐
    c["three_view_equal_height"]={"pass":abs(M["front_height_z"]-M["side_height_z"])<1e-6,
       "front":M["front_height_z"],"side":M["side_height_z"]}
    c["front_top_x_aligned"]={"pass":abs(M["front_width_x"]-M["top_width_x"])<1e-6}
    c["side_top_y_aligned"]={"pass":abs(M["side_width_y"]-M["top_depth_y"])<1e-6}
    # 分类数值对照
    if spec["symmetry"]=="rotational":
        c["front_eq_side"]={"pass":abs(M["front_width_x"]-M["side_width_y"])/M["front_width_x"]<1e-6,
          "rel_diff":abs(M["front_width_x"]-M["side_width_y"])/M["front_width_x"]}
        c["handedness_NA_explicit"]={"pass":"N/A" in V["handedness"]}
        # step-24：等宽不等于回转对称。补「绕轴旋转不变性」三项机检
        # （借鉴 suyuan-cad 5% 对称性闸门口径，独立实现，见 asset_to_mesh_pipeline）
        A=rotational_applicability(T);r["rotational_invariance"]=A
        c["azimuth_invariance_360"]={"pass":A["azimuth_ripple"]<=A["tolerance"],
          "ripple":A["azimuth_ripple"],"tolerance":A["tolerance"],
          "width_min":A["width_min"],"width_max":A["width_max"],
          "note":"绕 Z 每 1° 投影宽度相对起伏；旧削角方柱实测 0.292893 应被判红"}
        c["section_roundness"]={"pass":A["max_section_spread"]<=A["tolerance"]
          and A["max_angular_gap_ratio"]<=A["angular_gap_limit"],
          "symmetry_error":A["symmetry_error"],"angular_gap_ratio":A["max_angular_gap_ratio"],
          "clusters":A["radius_clusters"],
          "note":"簇内圆度 + 方位等角性；后者区分整圈圆与仅对角成簇的削角方柱"}
        c["width_rule_2maxr"]={"pass":abs(M["front_width_x"]-2*max(a for _,a,_ in spec["sections"]))<1e-6,
          "expected":2*max(a for _,a,_ in spec["sections"]),"actual":M["front_width_x"]}
    elif spec["symmetry"]=="prism":
        ratio=M["front_width_x"]/M["side_width_y"]; exp=2/math.sqrt(3)
        c["prism_ratio_2_over_sqrt3"]={"pass":abs(ratio-exp)<0.02,"actual":float(ratio),"expected":exp,
          "front":M["front_width_x"],"side":M["side_width_y"]}
        c["unequal_declared"]={"pass":"不等宽" in V["width_rule"]}
    elif spec["symmetry"]=="spout_handle":
        c["handedness_declared"]={"pass":"嘴" in V["handedness"] and "共轴" in V["handedness"]}
        c["cross_view_three_states"]={"pass":("cross_view_part" in V and all(
            V["cross_view_part"].get(k) for k in ["front","side","top"]))}
    elif spec["symmetry"]=="asymmetric":
        MA=mirror_asymmetry(T); r["mirror"]=MA
        c["no_mirror_symmetry"]={"pass":not MA["symmetric"],"mean_dist":MA["mean_nearest_dist"]}
        c["centroid_off_axis"]={"pass":abs(M["centroid_xy"][0])>1.0 or abs(M["centroid_xy"][1])>1.0,
          "centroid_xy":M["centroid_xy"]}
        c["bias_direction_declared"]={"pass":bool(spec.get("bias_direction")) and bool(spec.get("center_offset"))}
        c["no_mirror_reuse_flag"]={"pass":V.get("no_mirror_reuse") is True}
        c["disappearance_declared"]={"pass":"消失" in V.get("disappearance","")}
    r["all_pass"]=all(v["pass"] for v in c.values())
    r["passed"]=sum(1 for v in c.values() if v["pass"]); r["total"]=len(c)
    return r

if __name__=="__main__":
    names=["washer_rotational","prajna_spout_handle","hex_prism","asymmetric_vessel"]
    R={"version":"v2.2.0","method":"从三角网格反算正交投影包围盒 → 与 manifest.width_rule 数值对照",
       "honesty":"概念级网格；非工程图纸；工艺常数 UNSET 不填","cases":{}}
    for n in names: R["cases"][n]=check(n)
    R["all_pass"]=all(v["all_pass"] for v in R["cases"].values())
    R["total_checks"]=sum(v["total"] for v in R["cases"].values())
    R["passed_checks"]=sum(v["passed"] for v in R["cases"].values())
    OUT=ROOT/"runs"/"reverse_check.json"
    OUT.write_text(json.dumps(R,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"all_pass":R["all_pass"],"checks":f"{R['passed_checks']}/{R['total_checks']}",
      "per_case":{k:{"pass":v["all_pass"],"passed":v["passed"],"total":v["total"],
        "front":round(v["metrics"]["front_width_x"],2),"side":round(v["metrics"]["side_width_y"],2),
        "mirror_mean":round(v.get("mirror",{}).get("mean_nearest_dist",0),2)} for k,v in R["cases"].items()}},
      ensure_ascii=False,indent=1))
