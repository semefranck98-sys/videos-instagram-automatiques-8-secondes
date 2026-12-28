const{chromium}=require('playwright'),{spawn}=require('child_process'),A=process.argv[2],prev=process.argv[3]=='prev',fs=require('fs');
(async()=>{const b=await chromium.launch();// 4e argument : numeros des scenes a rendre, ex. 7 ou 8,9
let q=(process.argv[4]||'0,1,2,3,4,5,6,7,8,9').split(',').map(Number);const seule=q.length==1;
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/page.html');let i;
while((i=q.shift())!==undefined){await p.evaluate(i=>load(i),i);const m=await p.evaluate(()=>({n:C.n,d:C.fin||C.dur||8,c:C.caps.map(c=>c[0])}));fs.writeFileSync(`${A}/m${i}.json`,JSON.stringify(m));
if(prev){for(const t of[0,1.6,3.2,4.6,5.8,7.8].map(t=>t*m.d/8)){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${A}/q${i}_${t}.png`})}continue}
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-i',`${A}/b${i}.wav`,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-ac','2','-ar','44100','-b:a','192k','-t',String(m.d),'-movflags','+faststart',`${__dirname}/../videos/${m.n}.mp4`],{stdio:['pipe','inherit','inherit']});
// une seule scene demandee : 4 pages se partagent les images
const N=Math.round(30*m.d),ps=[p];if(seule)for(let j=0;j<3;j++){const z=await b.newPage({viewport:{width:1080,height:1920}});await z.goto('file://'+__dirname+'/page.html');await z.evaluate(i=>load(i),i);ps.push(z)}
for(let n=0;n<N;n+=ps.length){for(const s of await Promise.all(ps.slice(0,N-n).map(async(z,j)=>{await z.evaluate(t=>seek(t),(n+j)/30);return z.screenshot({type:'jpeg',quality:94})})))if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r))}}));await b.close()})()
