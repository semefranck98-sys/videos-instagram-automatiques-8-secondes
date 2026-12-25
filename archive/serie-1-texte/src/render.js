const{chromium}=require('playwright'),{spawn}=require('child_process'),A=process.argv[2],prev=process.argv[3];
const names=['01-balance-apres-noel','02-crunchs','03-week-end','04-pintes','05-reveillon','06-resolution-2027','07-je-reprends-lundi'];
(async()=>{const b=await chromium.launch();let q=[0,1,2,3,4,5,6];
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+__dirname+'/page.html');let i;
while((i=q.shift())!==undefined){await p.evaluate(i=>load(i),i);
if(prev){for(const t of[0,2.3,5.6,7.9]){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${A}/p${i}_${t}.png`})}continue}
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-i',`${A}/a${i}.wav`,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t','8','-movflags','+faststart',`${__dirname}/../videos/${names[i]}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let n=0;n<240;n++){await p.evaluate(t=>seek(t),n/30);const s=await p.screenshot({type:'jpeg',quality:95});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r))}
f.stdin.end();await new Promise(r=>f.on('close',r))}}));await b.close()})()
