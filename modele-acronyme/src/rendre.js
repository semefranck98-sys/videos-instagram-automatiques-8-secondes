// node rendre.js <config.json> <sortie.mp4> demo
// node rendre.js <config.json> <sortie.mp4> <video.mp4> [debut:duree[:vitesse],...]
// Les plans sont mis bout a bout. Sans plans : les premieres secondes. Toujours sans son.
const{chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),path=require('path');
const[,,cf,out,src,plans]=process.argv,C=JSON.parse(fs.readFileSync(cf)),N=Math.round(C.duree*30),demo=src=='demo';
// fond de demonstration : le bonhomme enchaine les squats et vient vers la camera
const FOND=t=>{const e=x=>x*x*(3-2*x),c=(a,b)=>e(cl((t-a)/(b-a)));
 const z=t<2.7?1.05+.55*c(.5,2.7):t<4.2?1.6-.5*c(2.7,4.2):t<6.4?1.1+1.9*c(4.4,6.4):1.9-.2*c(6.4,7.2);
 const q=t<6.4?.5-.5*Math.cos(t*2*Math.PI/1.6):0;
 g.innerHTML=`<rect y="1230" width="1080" height="690" fill="#0B1D3C"/>`+man({x:540,y:1240+(z-1)*330,s:z,b:.95,face:t<2.7?'smug':t<6.4?'happy':'wink',hat:'band',sq:q,l:[-128,-185],r:[128,-185]},t);k.innerHTML=''};
(async()=>{const b=await chromium.launch(),np=async f=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.error(e.message));await p.goto('file://'+f);return p};
const p=await np(path.join(__dirname,C.page||'texte.html'));await p.evaluate(c=>load(c),C);
const fit='scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p';let inp,fc,fd;
if(demo){fd=await np(path.join(__dirname,'../../attraction/src/page.html'));await fd.evaluate(()=>load(0));inp=[];fc=''}
else{const pr=(...a)=>execFileSync('ffprobe',['-v','error',...a,'-of','csv=p=0',src]).toString().trim(),L=parseFloat(pr('-show_entries','format=duration'));
 if(/arib-std-b67|smpte2084/.test(pr('-select_streams','v:0','-show_entries','stream=color_transfer')))console.warn('ATTENTION : video HDR, convertir en SDR avant (couleurs delavees sinon)');
 const S=(plans||'0:'+C.duree).split(',').map(s=>s.split(':').map(Number));const T=S.reduce((a,s)=>a+s[1]/(s[2]||1),0);
 if(Math.abs(T-C.duree)>.05)throw Error(`Les plans font ${T} s, il faut ${C.duree} s`);S.forEach(s=>{if(s[0]+s[1]>L+.05)throw Error(`Plan ${s} : la video ne fait que ${L} s`)});
 inp=S.flatMap(s=>['-ss',s[0],'-t',s[1],'-i',src]).map(String);
 fc=S.map((s,i)=>`[${i+1}:v]setpts=(PTS-STARTPTS)/${s[2]||1},${fit}[s${i}];`).join('')+S.map((s,i)=>`[s${i}]`).join('')+`concat=n=${S.length}:v=1[f];[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[x];[f][x]overlay=eof_action=repeat,`}
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v',demo?'mjpeg':'png','-r','30','-i','-',...inp,...(demo?['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p']:['-filter_complex',fc+'format=yuv420p[o]','-map','[o]']),'-an','-c:v','libx264','-crf','17','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-frames:v',String(N),'-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
const fin=new Promise(r=>f.on('close',r));f.stdin.on('error',()=>{});
for(let n=0;n<N;n++){const t=n/30;await p.evaluate(t=>seek(t),t);let s=await p.screenshot({omitBackground:true});
 if(demo){await fd.evaluate(`(${FOND})(${t})`);await fd.evaluate(u=>new Promise(r=>{let i=document.getElementById('ov')||document.body.appendChild(Object.assign(new Image,{id:'ov'}));i.style='position:absolute;inset:0';i.onload=r;i.src=u}),'data:image/png;base64,'+s.toString('base64'));s=await fd.screenshot({type:'jpeg',quality:94})}
 if(!f.stdin.write(s))await Promise.race([fin,new Promise(r=>f.stdin.once('drain',r))])}
f.stdin.end();const code=await fin;await b.close();process.exit(code)})().catch(e=>{console.error(e.message);process.exit(1)});
