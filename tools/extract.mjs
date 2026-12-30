// Decodes every table, stat text and passive tree of the installed game into one JSON file. gamedata.py runs it: node extract.mjs GAMEFOLDER OUTFILE, in the folder that holds node_modules.
// It only reads the game. The decoder and the names of the columns are SnosMe's: https://github.com/SnosMe/poe-dat-viewer
import fs from 'node:fs'
import {pathToFileURL as url} from 'node:url'
const [,,game,out]=process.argv,lib=n=>import(url(process.cwd()+'/node_modules/'+n)),seen={}
const {FileLoader,readIndexBundle,getDirContent,decompressSliceInBundle,decompressedBundleSize}=await lib('pathofexile-dat/dist/bundles.js'),{readDatFile,readColumn,getHeaderLength}=await lib('pathofexile-dat/dist/dat.js'),{SCHEMA_URL}=await lib('pathofexile-dat-schema/dist/index.js')
const files=await FileLoader.create({fetchFile:async n=>seen[n]??=fs.readFileSync(game+'/Bundles2/'+n)}),schema=await(await fetch(SCHEMA_URL)).json()
const number={u16:[true,2],u32:[true,4],i16:[false,2],i32:[false,4],enumrow:[false,4]},tables={},bad=[]
for(const t of schema.tables.filter(t=>t.validFor&2)){const raw=await files.tryGetFileContents(`Data/Balance/${t.name}.datc64`);if(!raw)continue
  const dat=readDatFile('.datc64',raw),refs={},cols=[];let offset=0
  try{t.columns.forEach((c,i)=>{const s=number[c.type],name=c.name||'?'+i,h={offset,type:{array:c.array,interval:c.interval,integer:s&&{unsigned:s[0],size:s[1]},decimal:c.type=='f32'?{size:4}:undefined,string:c.type=='string'?{}:undefined,boolean:c.type=='bool'?{}:undefined,key:c.type=='row'||c.type=='foreignrow'?{foreign:c.type=='foreignrow'}:undefined}}
      offset+=getHeaderLength(h,dat);if(c.references)refs[name]=c.references.table;if(c.type!='array')cols.push([name,readColumn(h,dat)])})}catch(e){bad.push(t.name)}
  tables[t.name]={refs,cols:cols.map(c=>c[0]),rows:Array.from({length:dat.rowCount},(_,i)=>cols.map(c=>c[1][i]))}}
// A list of fixed names that is not a table of its own, such as prefix and suffix
const enums={};for(const e of schema.enumerations.filter(e=>e.validFor&2))enums[e.name]=[...Array(e.indexing).fill(null),...e.enumerators]
const open=b=>{const o=new Uint8Array(decompressedBundleSize(b));decompressSliceInBundle(b,0,o);return o},index=readIndexBundle(open(fs.readFileSync(game+'/Bundles2/_.index.bin'))),paths=open(index.pathRepsBundle)
const text=async p=>Buffer.from(await files.getFileContents(p)).toString('utf16le').replace(/^\uFEFF/,'').replace(/\r/g,''),words={}
for(const d of ['data/statdescriptions','data/statdescriptions/specific_skill_stat_descriptions'])for(const p of getDirContent(d,paths,index.dirsInfo).files)if(p.endsWith('.csd'))words[p]=(await text(p)).replace(/\tlang "[^]*?(?=\n(?:description|no_description|include)|$)/g,'')
const tree=Buffer.from(await files.getFileContents('metadata/passiveskillgraph.psg')).toString('base64')
fs.writeFileSync(out,JSON.stringify({tables,enums,words,tree}));console.log(Object.keys(tables).length+' tables'+(bad.length?', partly read: '+bad.join(', '):''))
