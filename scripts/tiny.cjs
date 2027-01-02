const fs=require('node:fs'),z=require('node:zlib'),path=require('node:path')
const read=f=>fs.readFileSync(path.join(process.argv[2],f))
const x=new WebAssembly.Instance(new WebAssembly.Module(read('tinyasr.wasm')),{env:{now:()=>performance.now()/1000}}).exports
function put(b){const p=x.tinyasr_alloc(b.length);new Uint8Array(x.memory.buffer).set(b,p);return [p,b.length]}
function str(p){const b=Buffer.from(x.memory.buffer);return b.toString('utf8',p,b.indexOf(0,p))}
const err=x.tinyasr_alloc(512),lang=put(Buffer.from('bn\0'))[0]
const model=x.tinyasr_load(...put(z.gunzipSync(read('bn.tzf.gz'))),...put(z.gunzipSync(read('silero_vad.onnx.gz'))),err,512)
if(!model)throw Error(str(err))
function run(buf){
 const s=x.tinyasr_session_new(model,lang,x.tinyasr_clock(),4,0,err,512)
 if(!s)throw Error(str(err))
 const [p,n]=put(buf)
 try{
 const events=JSON.parse(str(x.tinyasr_session_push(s,p,n/4))).concat(JSON.parse(str(x.tinyasr_session_finish(s))))
 return events.filter(e=>e.type==='commit').flatMap(e=>e.words).map(w=>w.text).join(' ').trim()
 }finally{x.tinyasr_dealloc(p,n);x.tinyasr_session_free(s)}
}
require('node:readline').createInterface({input:process.stdin}).on('line',line=>{
 console.log(JSON.stringify(run(Buffer.from(line,'base64'))))
})

