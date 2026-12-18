// step-37 · 把 buildGeometry 默认参数下的线段/面片导出，供 SVG 对照板与门复用
const fs=require('fs'),path=require('path');
const G=require('./lotus_geometry.js');
const ROOT=path.resolve(__dirname,'..');
const P=Object.assign({},G.LOTUS_DEFAULT);
const out=G.buildGeometry(P,P.n);
fs.writeFileSync(path.join(ROOT,'runs/lotus_geometry_segments.json'),JSON.stringify({
  version:'step-37',params:P,stats:out.stats,seeds:out.seeds,petalCount:out.petalCount,
  segments:out.segs,faces:out.faces},null,0));
console.log(JSON.stringify({stats:out.stats,seeds:out.seeds.map(s=>s.id)},null,1));
