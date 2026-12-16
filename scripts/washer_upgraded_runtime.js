// step-33 · 升级版 3D 页无头真跑：几何逻辑 + 新增量綱面板一起跑
const fs = require('fs'), vm = require('vm'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(ROOT, 'washer_3d_upgraded.html'), 'utf8');
const js = html.match(/<script>([\s\S]*?)<\/script>/)[1];

const handlers = {};
const ctxCalls = { stroke: 0, fillRect: 0, moveTo: 0, lineTo: 0, fill: 0, beginPath: 0, setLineDash: 0 };
const ctx = new Proxy({}, {
  get(t, k) {
    if (k in ctxCalls) return (...a) => { ctxCalls[k]++; };
    if (k === 'canvas') return null;
    if (typeof t[k] === 'function') return t[k];
    if (t[k] !== undefined) return t[k];
    return (...a) => {};
  },
  set(t, k, v) { t[k] = v; return true; }
});
function el(id) {
  return {
    id, className: '', textContent: '', innerHTML: '', value: '32', width: 1000, height: 620,
    clientWidth: 1000, clientHeight: 620, dataset: {}, classList: { add(){}, remove(){} },
    getContext: () => ctx,
    addEventListener: (ev, fn) => { handlers['cv:' + ev] = fn; },
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 1000, height: 620 }),
  };
}
const els = {};
const rpButtons = ['ALL','length_mm','body_half_axis_ratio','projection_px_ratio',
  'nominal_ratio','dimensionless','angle_deg','count'].map(k => {
  const b = el('btn_' + k); b.dataset.k = k; return b;
});
const doc = {
  getElementById: id => (els[id] = els[id] || el(id)),
  querySelectorAll: sel => sel === '.rpbar button' ? rpButtons : []
};
const win = { addEventListener: (ev, fn) => { handlers['win:' + ev] = fn; } };
let rafCount = 0;
const sandbox = {
  document: doc, window: win, console,
  requestAnimationFrame: fn => { rafCount++; },
  Math, JSON, Map, Set, Array, Object, String, Number, Boolean, RegExp,
};
vm.createContext(sandbox);
const out = {};
try {
  vm.runInContext(js, sandbox, { timeout: 8000 });
  const S = sandbox;
  out.script_ran = true;
  // --- 原几何/交互逻辑必须完整保留 ---
  out.draw_exists = typeof S.draw === 'function';
  out.segments_exists = typeof S.segments === 'function';
  const probe = [[60,0,0],[0,0,108],[37,21,64]];
  out.rot_orthonormal = probe.every(p => Math.abs(Math.hypot(...S.rot(p)) - Math.hypot(...p)) < 1e-6);
  out.z_is_vertical = S.project([0,0,108])[1] < S.project([0,0,0])[1] - 100;
  const counts = [6,8,16,32,48].map(n => [n, S.segments(n).length]);
  out.segment_counts = counts;
  out.segments_monotonic = counts.every((c,i) => i === 0 || c[1] > counts[i-1][1]);
  out.segments_n32 = counts.find(c => c[0] === 32)[1];
  out.handlers = Object.keys(handlers).sort();
  out.event_handlers_ok = ['cv:mousedown','cv:touchstart','cv:touchmove','cv:touchend','cv:wheel',
    'win:mousemove','win:mouseup'].every(k => k in handlers);
  const yawOf = () => parseFloat((els.hud.textContent.match(/yaw (-?[\d.]+)/) || [0,NaN])[1]);
  const yaw0 = yawOf();
  handlers['cv:mousedown']({ offsetX:100, offsetY:100 });
  handlers['win:mousemove']({ clientX:220, clientY:130 });
  handlers['win:mouseup']({});
  out.drag_changed_yaw = Math.abs(yawOf() - yaw0) > 5;
  S.setMode('spec'); out.badge_spec = els.badge.textContent;
  S.setMode('solid'); out.badge_solid = els.badge.textContent;
  S.setMode('wire');
  els.rng.oninput({ target: { value: '6' } });
  out.nval_after_slider = els.nval.textContent;
  S.loop();
  out.raf_called = rafCount > 0;
  out.canvas_ops = ctxCalls;
  out.canvas_drawn = ctxCalls.stroke > 100 && ctxCalls.lineTo > 100;
  // --- 新增量綱面板 ---
  // const 不挂 sandbox（与原 runtime 同），改用面板 DOM 黑盒计数
  out.ratio_nodes = (els.rpBody.innerHTML.match(/<td>W\d\d<\/td>/g) || []).length;
  out.panel_rows = (els.rpBody.innerHTML.match(/<tr/g) || []).length;
  out.renderRP_exists = typeof S.renderRP === 'function';
  out.panel_rendered = /W01/.test(els.rpBody.innerHTML) && /W25/.test(els.rpBody.innerHTML);
  out.panel_count_text = els.rpCount.textContent;
  out.panel_warn = /值近 ≠ 同一量/.test(els.rpWarn.innerHTML) && /11.04/.test(els.rpWarn.innerHTML);
  // 模拟点「角度」过滤按钮
  const angBtn = rpButtons.find(b => b.dataset.k === 'angle_deg');
  angBtn.onclick();
  out.filter_angle_rows = (els.rpBody.innerHTML.match(/W1[23]/g) || []).length;
  out.filter_angle_only = /angle_deg/.test(els.rpBody.innerHTML) &&
    !/body_half_axis_ratio/.test(els.rpBody.innerHTML);
  renderAllBtn();
  function renderAllBtn(){ const b = rpButtons.find(x=>x.dataset.k==='ALL'); b.onclick(); }
  out.panel_restored = /W25/.test(els.rpBody.innerHTML);
  out.all_pass = out.script_ran && out.draw_exists && out.rot_orthonormal && out.z_is_vertical
    && out.segments_monotonic && out.event_handlers_ok && out.drag_changed_yaw
    && out.nval_after_slider.startsWith('n=6') && out.raf_called && out.canvas_drawn
    && out.badge_spec.includes('譜系高亮') && out.badge_solid.includes('實體模式')
    && out.ratio_nodes === 25 && out.renderRP_exists && out.panel_rendered
    && out.panel_warn && out.filter_angle_only && out.panel_restored;
} catch (e) {
  out.all_pass = false; out.error = String(e && e.stack || e);
}
fs.writeFileSync(path.join(ROOT, 'runs/washer_upgraded_runtime.json'), JSON.stringify(out, null, 2));
console.log(JSON.stringify({all_pass: out.all_pass, ratio_nodes: out.ratio_nodes,
  panel_rendered: out.panel_rendered, filter_angle_rows: out.filter_angle_rows,
  canvas_drawn: out.canvas_drawn, error: out.error}, null, 1));
