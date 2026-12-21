// Run in a fresh shot directory, with shot.wasm built from this package.
const fs=require('node:fs'), {spawn,execFileSync}=require('node:child_process');
const {once}=require('node:events');
const [action,name,video,track]=process.argv.slice(2);
const mode=['rough','demo','post'].indexOf(action);
function check(test,msg){if(!test)throw Error(msg)}
check(mode>=0 && /^[a-zA-Z0-9_-]+[.]mp4$/.test(name) && (mode!==2 || (video && track)),
  'Use rough out.mp4 | demo out.mp4 | post out.mp4 plate.mp4 track.json');
check(!fs.existsSync(name),'Use a new output name');
const mod=new WebAssembly.Module(fs.readFileSync('shot.wasm'));
check(!WebAssembly.Module.imports(mod).length,'Unexpected imports');
const lib=new WebAssembly.Instance(mod,{}).exports;
const buf=(at,size)=>Buffer.from(lib.memory.buffer,at,size);
const bytes=1280*720*3,src=buf(lib.input(),bytes),dst=buf(lib.output(),bytes);
if(mode){
 const rgba=execFileSync('ffmpeg',['-v','error','-start_number','1','-i','coach/%04d.png','-pix_fmt','rgba','-f','rawvideo','-'],{maxBuffer:18000000});
 check(rgba.length===21*640*240*4,'Expected 21 RGBA images, 640 by 240');
 rgba.copy(buf(lib.texture(),rgba.length));
}
// Frame, mount centre, reference length, clockwise degrees, view, haze, opacity, left and right reveal edges.
let keys=[[0,919,319,101,4,6,.37,1,-5,1285],[86,778,295,131,1,9,.32,1,-5,1285],
 [140,681,271,163,-3,12,.26,1,-5,1285],[195,545,235,185,5,14,.20,1,-5,1285],[239,453,216,204,0,17,.18,1,-5,1285]];
if(mode===2){
 keys=JSON.parse(fs.readFileSync(track,'utf8').replace(/^\uFEFF/,''));
 const path=require('node:path').resolve(video);
 check(fs.statSync(path).isFile(),'Need local footage');
 const v=JSON.parse(execFileSync('ffprobe',['-v','error','-select_streams','v:0','-show_streams','-of','json',path])).streams[0];
 check(v.width===1280 && v.height===720 && v.avg_frame_rate==='24/1' && v.r_frame_rate==='24/1' &&
  Number(v.nb_frames)===240 && Number(v.start_time)===0 && !v.side_data_list?.some(s=>s.rotation),
  'Use an unrotated 1280x720 MP4 with 240 frames at constant 24 fps starting at zero');
}
check(Array.isArray(keys)&&keys.length>=2&&keys[0][0]===0&&keys.at(-1)[0]===239,'Cover frames 0 through 239');
keys.forEach((r,i)=>{
 check(r.length===10 && r.every(Number.isFinite) && Number.isInteger(r[0]) && (!i||keys[i-1][0]<r[0])
  && r[3]>=1 && r[5]>=0 && r[5]<=20 && r[6]>=0 && r[6]<=1 && r[7]>=0 && r[7]<=1 && r[8]<=r[9],
 'Invalid track row '+i);
});
function pose(n){
 const i=keys.findIndex(r=>r[0]>=n);
 if(!i)return keys[0];
 const a=keys[i-1],b=keys[i],t=(n-a[0])/(b[0]-a[0]);
 return a.map((v,j)=>v+(b[j]-v)*t);
}
async function main(){
 const path=mode===2?require('node:path').resolve(video):null;
 const raw=['-f','rawvideo','-pix_fmt','rgb24'];
 const dec=path?spawn('ffmpeg',['-v','error','-xerror','-i',path,'-map','0:v:0','-an','-fps_mode','passthrough',...raw,'-'],{stdio:['ignore','pipe','inherit']}):null;
 const audio=path?['-i',path,'-map','0:v','-map','1:a:0?','-c:a','copy']:[];
 const enc=spawn('ffmpeg',['-v','error','-xerror','-n',...raw,'-s','1280x720','-framerate','24','-i','-',...audio,
  '-vf','scale=out_color_matrix=bt709','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
  '-c:v','libx264','-crf','15','-preset','fast','-movflags','+faststart',name],{stdio:['pipe','ignore','inherit']});
 const done=once(enc,'close'),decoded=dec?once(dec,'close'):null;
 let n=0,filled=0;
 async function draw(){
  check(n<240,'Extra frame');
  const [,x,y,size,degrees,angle,haze,opacity,left,right]=pose(n);
  const r=degrees*Math.PI/180;
  lib.render(mode,n/239,x,y,size,Math.cos(r),Math.sin(r),angle,haze,opacity,left,right);
  n++;
  if(!enc.stdin.write(Buffer.from(dst)))await once(enc.stdin,'drain');
 }
 try{
  if(dec){
   for await(const chunk of dec.stdout){
    for(let j=0;j<chunk.length;){
     const k=Math.min(bytes-filled,chunk.length-j);
     chunk.copy(src,filled,j,j+k);filled+=k;j+=k;
     if(filled===bytes){await draw();filled=0}
    }
   }
   check((await decoded)[0]===0&&!filled,'Incomplete decode');
  }else while(n<240)await draw();
  enc.stdin.end();
  check((await done)[0]===0&&n===240,'Incomplete encode');
  console.log(name,n,'frames');
 }finally{
  if(dec && dec.exitCode===null)dec.kill();
  if(enc.exitCode===null)enc.kill();
 }
}
main().catch(e=>{console.error(e);process.exitCode=1});
