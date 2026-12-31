// node render.js <filmdir> <first> <last> [w h] [step] [query]   Renders recorded frames to <filmdir>/jpg.
const http=require('http'),fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const [,,D,a,b,w=1080,h=1920,step=1,query='']=process.argv;const THREE=process.env.THREE||path.join(D,'../npm/node_modules/three');
fs.mkdirSync(D+'/jpg',{recursive:true});
const srv=http.createServer((q,z)=>{const u=decodeURIComponent(q.url.split('?')[0]);
 if(u.startsWith('/save/')){const c=[];q.on('data',x=>c.push(x));q.on('end',()=>{fs.writeFileSync(`${D}/jpg/${u.slice(6).padStart(5,'0')}.jpg`,Buffer.concat(c));z.end()});return}
 const f=u.startsWith('/film/tex/')?path.join(D,'../tex',u.slice(10)):u.startsWith('/three/')?THREE+u.slice(6):u.startsWith('/film/')?D+u.slice(5):__dirname+'/render.html';
 fs.readFile(f,(e,d)=>{z.writeHead(e?404:200,{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream'});z.end(d)})}).listen(0,async()=>{
 const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await br.newPage({viewport:{width:+w,height:+h}});
 p.on('console',m=>{const t=m.text();if(!/GPU stall/.test(t))console.log(t)});p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto(`http://localhost:${srv.address().port}/?${query}`);await p.waitForFunction('window.ready',{timeout:120000});
 let t=Date.now(),n=0;for(let i=1;i<=+b;i++){await p.evaluate(i=>window.apply(i),i);if(i>=+a&&(i-a)%step==0){await p.evaluate(()=>window.render());n++;if(n%50==0)console.log(i,((Date.now()-t)/n).toFixed(0)+'ms/frame')}}
 console.log('done',n,((Date.now()-t)/Math.max(1,n)).toFixed(0)+'ms/frame');await br.close();srv.close()});
