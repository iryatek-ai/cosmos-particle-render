const fs=require('fs'),cp=require('child_process'),path=require('path')
const root=process.env.MODULES||'./node_modules'
const {chromium}=require(path.resolve(root,'playwright-core'))
const [size,part,...times]=process.argv.slice(2)
const W=Number(size), H=W*16/9
;(async()=>{
let browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',headless:true,args:['--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']})
try{
let page=await browser.newPage({viewport:{width:W,height:H}})
page.on('pageerror',err=>console.error(err))
page.on('console',m=>{if(m.type()==='error')console.error(m.text())})
let files={'three.js':root+'/three/build/three.module.js','three.core.js':root+'/three/build/three.core.js','OBJLoader.js':root+'/three/examples/jsm/loaders/OBJLoader.js','film.js':'film.js','earth.jpg':'earth.jpg','clouds.png':'clouds.png'}
await page.route('**/*',async r=>{
let key=new URL(r.request().url()).pathname.slice(1)
if(!key)return r.fulfill({contentType:'text/html',body:'<script type="importmap">{"imports":{"three":"/three.js"}}</script>'})
if(!Object.hasOwn(files,key))return r.abort()
return r.fulfill({path:path.resolve(files[key]),contentType:key.endsWith('.js')?'application/javascript':undefined})
})
await page.goto('http://localhost/')
await page.evaluate(async w=>{window.draw=await (await import('/film.js')).default(w)},W)
async function frame(t){return Buffer.from(await page.evaluate(t=>draw(t),t),'base64')}
if(part==='test'){
 for(let t of times)fs.writeFileSync('still'+t+'.jpg',await frame(+t))
}else{
 let i=Number(part),ff=cp.spawn(process.env.FFMPEG||'ffmpeg',['-hide_banner','-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-','-pix_fmt','yuv420p','-preset','veryfast','-crf','14','part'+i+'.mp4'],{stdio:['pipe','inherit','inherit']})
 let finished=new Promise(res=>ff.on('close',res))
 let bounds=[0,240,510,750,990,1230,1470,1710,1950,2190,2430,2670,2850,2999]
 for(let j=bounds[i];j<bounds[i+1];j++){
  let data=await frame(j/30)
  if(!ff.stdin.write(data))await new Promise(res=>ff.stdin.once('drain',res))
  if(j%60===0)console.log(j,new Date().toISOString())
 }
 ff.stdin.end();if(await finished)throw Error('ffmpeg failed')
}
}finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1})

