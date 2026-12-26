const fs=require('fs'),path=require('path'),G=require('./lotus_4d_geometry.js');
const ROOT=path.resolve(__dirname,'..'),P=Object.assign({},G.LOTUS4D_DEFAULT);
const geo=G.buildGeometry(P,P.n),m=G.metrics4D(geo);
fs.writeFileSync(path.join(ROOT,'runs/lotus_4d_truth/geometry_metrics.json'),JSON.stringify({
 version:'step-38',params:P,stats:geo.stats,metrics:m,seeds:geo.seeds,petalCount:geo.petalCount,
 phases:geo.seeds.map(s=>G.ninePhase(s.id))},null,1));
console.log(JSON.stringify({stats:geo.stats,d1:m.d1.S_over_Vd,d2:m.d2.areas,d3:m.d3.ripple,
 d4_iq_drift:m.d4.iq_drift,phases:geo.seeds.map(s=>G.ninePhase(s.id))},null,1));
