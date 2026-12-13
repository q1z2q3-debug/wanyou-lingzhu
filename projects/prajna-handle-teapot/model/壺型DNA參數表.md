# 壺型 DNA 參數表（TASK-024 閉環 · v0.9.5）

> **概念尺度參數，非工程尺寸**；用於「同一壺型」的機器可校驗，不用於加工或燒成。

| 鍵 | 值 | 含義 |
|---|---|---|
| `profile_type` | `chamfered_rect_with_rounded_corners` | 輪廓類型：削角矩形 + 頂點圓角 |
| `chamfer` | `16.0` | 四角削角量 → 4 條斜棱面 |
| `corner_round` | `3.2` | 8 頂點圓角過渡半徑（小，保硬棱） |
| `edge_steps` | `9` | 每條直邊分段 |
| `corner_steps` | `4` | 每段圓角分段 |
| `body_half_w` | `60.0` | 腹半寬 |
| `body_half_d` | `60.0` | 腹半深 |
| `body_height` | `108.0` | 壺身高 |
| `shoulder_z` | `96.0` | 肩起點 |
| `lid_seat_z` | `108.0` | 蓋台高度 |
| `lid_seat_r` | `44.0` | 蓋台半徑 |
| `lid_top_z` | `113.5` | 蓋頂 |
| `knob_r` | `6.0` | 珠鈕半徑 |
| `knob_z` | `116.0` | 珠鈕中心高 |
| `vent_hole_r` | `1.6` | 透氣孔半徑（示意） |
| `vent_hole_dx` | `11.0` | 透氣孔 X 偏距 |
| `spout_type` | `wedge_faceted_taper` | 嘴體類型：楔形四棱台（非圓管） |
| `junction_type` | `shoulder_facet_coplanar_embed` | 連接類型：肩棱面共面嵌入 |
| `spout_root_x` | `60.0` | 嘴根所在的 +X 直棱面 |
| `spout_root_z` | `80.0` | 嘴根中心高 |
| `spout_root_half_y` | `14.0` | 嘴根半寬（沿 Y） |
| `spout_root_half_h` | `12.0` | 嘴根半高（沿 Z） |
| `spout_tip_half_y` | `10.0` | 嘴端半寬 |
| `spout_tip_half_h` | `9.0` | 嘴端半高 |
| `spout_tip_z_bias` | `5.0` | 嘴端上翹偏置 |
| `spout_mouth_r_y` | `6.6` | 斜切橢圓口半寬 |
| `spout_mouth_r_h` | `6.0` | 斜切橢圓口半高 |
| `spout_root_blend` | `0.8` | 棱面融合領圈外擴量 |
| `spout_root_blend_len` | `1.2` | 領圈縱深 |
| `spout_elev_deg` | `32.0` | 嘴仰角 |
| `spout_len` | `44.0` | 嘴軸長度 |
| `spout_topology` | `radial_fan_grid_from_junction_to_mouth` | 拓撲類型：連接處→嘴口的放射扇網格 |
| `radial_fan_count` | `24` | 放射經線數 |
| `radial_source_radius_ratio` | `0.1` | 連接處源環收縮比（越小程序越密） |
| `radial_sections` | `7` | 放射斷面數 |
| `topology_export` | `glb LINES(mode=1) + fine-tube in obj/stl` | 拓撲線導出方式 |
| `handle_span_half` | `50.0` | 提梁半跨 |
| `handle_base_z` | `104.0` | 提梁腳高 |
| `handle_rise` | `86.0` | 拱高 |
| `handle_tube_r` | `5.0` | 提梁管徑 |
| `grip_tube_r` | `7.0` | 握段管徑 |
| `grip_arc_t0` | `0.35` |  |
| `grip_arc_t1` | `0.65` |  |
| `grip_rings` | `22` | 藤編環數 |
| `lug_ring_r` | `9.0` | 掛耳環半徑 |
| `lug_tube_r` | `2.5` | 掛耳管徑 |
| `plaque_center` | `[-28.0, -60.45, 48.0]` | 銘牌中心 |
| `plaque_half_w` | `9.0` | 銘牌半寬 |
| `plaque_half_h` | `23.0` | 銘牌半高 |
| `handedness` | `spout = +X, no side handle, handle plane = Y0 (front-back symmetry plane)` | 手性／對稱面 |
| `unit` | `concept mm (NOT engineering dimension)` | 單位 |

## 三態可校驗（由幾何自動成立）

- 整根提梁位於 **Y=0 平面** → 正視（沿 -Y）= 拱環；側視（沿 X）= 豎桿；俯視（沿 Z）= 橫帶。
- `handedness = spout +X`：嘴在右、無側把；俯視嘴向右凸出。
- **嘴身連接（G-23）**：`junction_type = shoulder_facet_coplanar_embed`；嘴根環落在壺身 +X 直棱面 `x=60`、z∈[68,92]、y∈[±14]，以「棱面融合領圈」一體化過渡，再經中段收束至斜切端面 `ctip`；口部為**斜切橢圓口 + 深色內腔**，非正圓管口。可校驗：根部環的四條邊全部落在該棱面有效範圍內，且與 `element-sheet.md` 的連接描述一致。
- **放射型拓撲（G-24）**：`spout_topology=radial_fan_grid_from_junction_to_mouth`；24 條經線從連接處源環密集收束、沿 6 個斷面扇形展開至斜切口沿，5 道緯線構成放射網格；`.glb` 含 `mode=1` LINES 純線拓撲，`.obj/.stl` 為細管幾何，非「只在預覽裡畫線」。
- **棱角可顯示**：`profile_type=chamfered_rect_with_rounded_corners`，`chamfer=16` 形成 4 條斜棱面、8 條直邊、8 段小圓角；F 組跨層聚合成貫通面法線並寫進 `.obj`/`.glb`/`.stl` 的 NORMAL，故硬棱在第三方軟體中亦可見（非僅預覽著色）。4 次對稱 → 正視與側視等寬，與棱柱「正側不等寬」規則區分。

> 校驗方式：讀 `dna.json` + `.glb` 分組名，逐項對照 `projects/prajna-handle-teapot/element-sheet.md`。