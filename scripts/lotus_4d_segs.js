const fs=require('fs'),path=require('path'),G=require('./lotus_4d_geometry.js');
const g=G.buildGeometry(G.LOTUS4D_DEFAULT,G.LOTUS4D_DEFAULT.n);
fs.writeFileSync(path.join(path.resolve(__dirname,'..'),'runs/lotus_4d_truth/segs.json'),
 JSON.stringify({segs:g.segs,faces:g.faces}));