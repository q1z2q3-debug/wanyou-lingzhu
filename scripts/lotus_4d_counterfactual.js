// step-38 · 正式判据与反事实共用同一组纯函数（内存变体，不写盘）
const fs=require('fs'),path=require('path'),vm=require('vm');
const ROOT=path.resolve(__dirname,'..');
const JS=fs.readFileSync(path.join(ROOT,'scripts/lotus_4d_geometry.js'),'utf8');
const html=fs.readFileSync(path.join(ROOT,'lotus_4d.html'),'utf8');
const js=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const S={Math,JSON,Map,Set,Array,Object,String,Number,Boolean,RegExp,console,parseFloat,parseInt};
vm.createContext(S);vm.runInContext(js.split('const cv=document')[0],S,{timeout:12000});

function checkPhases(ids){return ids.length===9&&new Set(ids).size===9
  &&ids.every(i=>i>=1&&i<=9)&&ids.map(S.ninePhase).join('/')==='0/40/80/120/160/200/240/280/320';}
function checkEngine(text){return !/<script[^>]+src=/.test(text)
  &&!text.includes('function(t,e){"object"==typeof exports')
  &&!/<(?:img|link|script)[^>]*(?:src|href)\s*=\s*["']https?:/.test(text)
  &&!/<circle|<ellipse/.test(text);}
function checkDims(M){return ['d1','d2','d3','d4'].every(k=>M[k]&&M[k].kind)
  &&M.d3.kind!=='equal_angle_line_density_ripple'
  &&Math.abs(M.d3.ripple-0.004604)>0.01
  &&M.d4.iq_drift===0&&M.d4.ripple_drift===0;}
function checkThreeViews(G,text){return ['front','side','top'].every(w=>{
  const hull=S.convexHull2D(G.verts.map(p=>S.projView(w,p)));
  return hull.length>=3&&G.verts.length===G.stats.vertices;})
  &&typeof S.projView==='function'&&/function drawViews\(\)/.test(text)
  &&/drawViews\(\);/.test(text);}
const COUNT_KEYS=['"gates"','"all_pass"','"echo_hits"','"echo_files"','"nodes"','"inert"','"active_evidence"'];
function countOnlyCheck(ls){return ls.every(l=>COUNT_KEYS.some(k=>l.includes(k)));}

const P=vm.runInContext('JSON.parse(JSON.stringify(D.defaults))',S);
const G=S.buildGeometry(P,32),M=S.metrics4D(G);
const real={phases:checkPhases(G.seeds.map(s=>s.id)),engine:checkEngine(html),
 dims:checkDims(M),views:checkThreeViews(G,html),count:countOnlyCheck(['+      "gates": 19,'])};
const cf={
 eight_phases:{pass:!checkPhases([1,2,3,4,5,6,7,8]),name:'八相位'},
 ten_phases:{pass:!checkPhases([1,2,3,4,5,6,7,8,9,10]),name:'十相位'},
 dup_phase:{pass:!checkPhases([1,2,3,4,5,6,7,8,8]),name:'重複編號'},
 external_engine:{pass:!checkEngine(html+'<script src="https://cdn.example/3d.js"></script>'),name:'外部引擎'},
 circle_primitive:{pass:!checkEngine(html.replace('</body>','<circle/></body>')),name:'圓原語'},
 dim_collision:{pass:!checkDims(Object.assign({},M,{d3:Object.assign({},M.d3,{ripple:0.004604,kind:'equal_angle_line_density_ripple'})})),name:'本體起伏冒充譜系起伏'},
 view_split_source:{pass:!checkThreeViews(Object.assign({},G,{verts:G.verts.slice(0,100)}),html),name:'三視換幾何源'},
 non_count_field:{pass:!countOnlyCheck(['+      "segments": 9999,']),name:'非計數欄位變動'},
};
const all=Object.values(cf).every(x=>x.pass)&&Object.values(real).every(Boolean);
console.log(JSON.stringify({real:real,counterfactual:cf,all_pass:all},null,1));
