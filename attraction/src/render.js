const{chromium}=require('playwright'),{spawn}=require('child_process'),A=process.argv[2],prev=process.argv[3]=='prev',fs=require('fs');
(async()=>{const b=await chromium.launch();let q=[0,1,2,3,4,5,6];
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/page.html');let i;
while((i=q.shift())!==undefined){await p.evaluate(i=>load(i),i);const m=await p.evaluate(()=>({n:C.n,c:C.caps.map(c=>c[0])}));fs.writeFileSync(`${A}/m${i}.json`,JSON.stringify(m));
if(prev){for(const t of[0,1.6,3.2,4.6,5.8,7.8]){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${A}/q${i}_${t}.png`})}continue}
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-i',`${A}/b${i}.wav`,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t','8','-movflags','+faststart',`${__dirname}/../videos/${m.n}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let n=0;n<240;n++){await p.evaluate(t=>seek(t),n/30);const s=await p.screenshot({type:'jpeg',quality:94});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r))}}));await b.close()})()
