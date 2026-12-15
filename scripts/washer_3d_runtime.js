// step-30 · 无头运行时验证：把 HTML 内嵌 JS 放进 vm，mock DOM/Canvas 后真跑一遍
// 用法：node scripts/washer_3d_runtime.js
const fs = require('fs'), vm = require('vm'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(ROOT, 'washer_3d.html'), 'utf8');
const js = html.match(/<script>([\s\S]*?)<\/script>/)[1];

const handlers = {};
const ctxCalls = { stroke: 0, fillRect: 0, moveTo: 0, lineTo: 0, fill: 0, beginPath: 0, setLineDash: 0 };
const ctx = new Proxy({}, {
  get(t, k) {
    if (k in ctxCalls) return (...a) => { ctxCalls[k]++; };
    if (k === 'canvas') return null;
    if (typeof t[k] === 'function') return t[k];
    if (t[k] !== undefined) return t[k];
    return (...a) => {};                       // 任何未知 Canvas 方法都给 noop
  },
  set(t, k, v) { t[k] = v; return true; }
});
function el(id) {
  const o = {
    id, className: '', textContent: '', value: '32', width: 1000, height: 620,
    clientWidth: 1000, clientHeight: 620,
    getContext: () => ctx,
    addEventListener: (ev, fn) => { handlers['cv:' + ev] = fn; },
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 1000, height: 620 }),
  };
  return o;
}
const els = {};
const doc = { getElementById: id => (els[id] = els[id] || el(id)) };
const win = { addEventListener: (ev, fn) => { handlers['win:' + ev] = fn; } };
let rafCount = 0;
const sandbox = {
  document: doc, window: win, console,
  requestAnimationFrame: fn => { rafCount++; },   // 不递归，避免无限 loop
  Math, JSON, Map, Array, Object, String, Number, Boolean, RegExp,
};
vm.createContext(sandbox);
const out = {};
try {
  vm.runInContext(js, sandbox, { timeout: 8000 });
  out.script_ran = true;
  const S = sandbox;
  out.draw_exists = typeof S.draw === 'function';
  out.segments_exists = typeof S.segments === 'function';
  // 1) 旋转矩阵保长（正交变换）；vm 里 let 变量不挂 sandbox，故黑盒测函数输出
  const probe = [[60, 0, 0], [0, 0, 108], [37, 21, 64]];
  out.rot_orthonormal = probe.every(p => {
    const q = S.rot(p);
    return Math.abs(Math.hypot(...q) - Math.hypot(...p)) < 1e-6;
  });
  // 2) 投影：z=108 的屏幕 y 应高于 z=0（向上）
  const p0 = S.project([0, 0, 0]), p1 = S.project([0, 0, 108]);
  out.z_is_vertical = p1[1] < p0[1] - 100;
  // 3) 线段数随 n 单调增
  const counts = [6, 8, 16, 32, 48].map(n => [n, S.segments(n).length]);
  out.segment_counts = counts;
  out.segments_monotonic = counts.every((c, i) => i === 0 || c[1] > counts[i - 1][1]);
  out.segments_n32 = counts.find(c => c[0] === 32)[1];
  // 4) 交互事件齐备
  out.handlers = Object.keys(handlers).sort();
  out.event_handlers_ok = ['cv:mousedown', 'cv:touchstart', 'cv:touchmove', 'cv:touchend', 'cv:wheel',
    'win:mousemove', 'win:mouseup'].every(k => k in handlers);
  // 5) 模拟一次拖拽，HUD 里的 yaw 读数必须改变（黑盒，不读 vm 内部 let）
  const yawOf = () => parseFloat((els.hud.textContent.match(/yaw (-?[\d.]+)/) || [0, NaN])[1]);
  const yaw0 = yawOf();
  handlers['cv:mousedown']({ offsetX: 100, offsetY: 100 });
  handlers['win:mousemove']({ clientX: 220, clientY: 130 });
  handlers['win:mouseup']({});
  const yaw1 = yawOf();
  out.drag_changed_yaw = Math.abs(yaw1 - yaw0) > 5;
  out.yaw_readout = [yaw0, yaw1];
  // 6) 模式 / 滑块 / 自动旋转函数可用
  S.setMode('spec'); out.badge_spec = els.badge.textContent;
  S.setMode('solid'); out.badge_solid = els.badge.textContent;
  S.setMode('wire');
  els.rng.oninput({ target: { value: '6' } });
  out.nval_after_slider = els.nval.textContent;
  S.loop();
  out.raf_called = rafCount > 0;
  out.canvas_ops = ctxCalls;
  out.canvas_drawn = ctxCalls.stroke > 100 && ctxCalls.lineTo > 100;
  out.all_pass = out.script_ran && out.draw_exists && out.rot_orthonormal && out.z_is_vertical
    && out.segments_monotonic && out.event_handlers_ok && out.drag_changed_yaw
    && out.nval_after_slider.startsWith('n=6') && out.raf_called && out.canvas_drawn
    && out.badge_spec.includes('譜系高亮') && out.badge_solid.includes('實體模式');
} catch (e) {
  out.all_pass = false; out.error = String(e && e.stack || e);
}
fs.writeFileSync(path.join(ROOT, 'runs/washer_3d_runtime.json'), JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 1));
