// The pictures of the passive tree as one sheet, for the map in the overlay. Path of Building ships them packed: zstd, then DDS with BC1 blocks.
// node tools/icons.mjs writes out/icons.png (64 pixels each, 32 in a row) and out/icons.json (picture name: place). They belong to Grinding Gear Games, so they stay out of this repository.
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const H=path.dirname(path.dirname(fileURLToPath(import.meta.url))),D=H+'/pob/src/TreeData/1_0/',S=64,ROW=32
const coords=JSON.parse(fs.readFileSync(D+'tree.json','utf8')).ddsCoords,all=[]
for(const [file,at] of Object.entries(coords)){ const m=file.match(/^skills_(\d+)_\1_BC1/); if(!m) continue
  const b=zlib.zstdDecompressSync(fs.readFileSync(D+file)),h=b.readUInt32LE(12),w=b.readUInt32LE(16),mips=Math.max(1,b.readUInt32LE(28)),start=b.toString('latin1',84,88)==='DX10'?148:128
  if(w<S||w%S&&w>2*S+S) continue
  const size=k=>Math.max(1,Math.ceil((w>>k)/4))*Math.max(1,Math.ceil((h>>k)/4))*8; let one=0; for(let k=0;k<mips;k++) one+=size(k)
  let k=0,skip=0; while(k+1<mips&&(w>>(k+1))>=S){skip+=size(k);k++}
  for(const [name,i] of Object.entries(at)) all.push([name,b.subarray(start+one*(i-1)+skip),w>>k]) }
const W=ROW*S,rows=Math.ceil(all.length/ROW),raw=Buffer.alloc((W*3+1)*rows*S),place={}
const rgb=c=>[(c>>11)*255/31,(c>>5&63)*255/63,(c&31)*255/31]
all.forEach(([name,b,w],n)=>{ place[name]=n; const X=n%ROW*S,Y=(n/ROW|0)*S,off=(w-S)>>1
  for(let y=0;y<S;y++) for(let x=0;x<S;x++){ const u=x+off,v=y+off,p=((v>>2)*Math.ceil(w/4)+(u>>2))*8,a=b.readUInt16LE(p),c=b.readUInt16LE(p+2),t=b[p+4+(v&3)]>>2*(u&3)&3,A=rgb(a),C=rgb(c),o=(W*3+1)*(Y+y)+1+(X+x)*3
    for(let q=0;q<3;q++) raw[o+q]=t===0?A[q]:t===1?C[q]:a>c?(t===2?2*A[q]+C[q]:A[q]+2*C[q])/3:t===2?(A[q]+C[q])/2:0 } })
const crc=b=>{const o=Buffer.alloc(4);o.writeUInt32BE(zlib.crc32(b));return o},chunk=(t,d)=>{const l=Buffer.alloc(4);l.writeUInt32BE(d.length);const x=Buffer.concat([Buffer.from(t),d]);return Buffer.concat([l,x,crc(x)])}
const head=Buffer.alloc(13); head.writeUInt32BE(W,0); head.writeUInt32BE(rows*S,4); head[8]=8; head[9]=2
fs.mkdirSync(H+'/out',{recursive:true}); fs.writeFileSync(H+'/out/icons.png',Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',head),chunk('IDAT',zlib.deflateSync(raw,{level:9})),chunk('IEND',Buffer.alloc(0))])); fs.writeFileSync(H+'/out/icons.json',JSON.stringify(place))
console.log(all.length+' pictures')
