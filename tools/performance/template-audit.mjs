// Isolated template comparison, NOT a live-site or tracking performance claim.
import fs from 'node:fs/promises';
import path from 'node:path';
import http from 'node:http';
import {gzipSync} from 'node:zlib';
import puppeteer from 'puppeteer-core';
import lighthouse from 'lighthouse';
import desktopConfig from 'lighthouse/core/config/desktop-config.js';
const root=process.env.PROJECT_ROOT, base=process.env.BASELINE_ROOT;
const out=path.join(root,'template-audit-results');
await fs.mkdir(out,{recursive:true});
let variant='before';
const server=http.createServer(async(req,res)=>{
 try {
  const dir=path.join(variant==='before'?base:root,'site_generator/build');
  let url=new URL(req.url,'http://localhost').pathname;
  if(url.endsWith('/')) url+='index.html';
  const file=path.resolve(dir,'.'+url);
  if(!file.startsWith(dir+'/')) throw Error('Invalid path');
  const bytes=await fs.readFile(file);
  const ext=path.extname(file);
  const types={'.html':'text/html; charset=utf-8','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png','.svg':'image/svg+xml','.woff2':'font/woff2','.js':'text/javascript','.json':'application/json'};
  res.setHeader('Content-Type',types[ext]||'application/octet-stream');
  // Current TTL for BOTH variants. A proposed Cloudflare rule is not active yet.
  res.setHeader('Cache-Control',ext==='.html'?'no-cache':'public, max-age=14400');
  if(['.html','.js','.svg','.json'].includes(ext)){res.setHeader('Content-Encoding','gzip');res.end(gzipSync(bytes));}
  else res.end(bytes);
 }catch{res.writeHead(404);res.end('Not found');}
});
await new Promise(resolve=>server.listen(4173,'127.0.0.1',resolve));
const url='http://127.0.0.1:4173/';
const launch=()=>puppeteer.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
const records=[];
try{
 for(const profile of ['mobile','desktop']){
  for(const selected of ['before','after','after','before','before','after']){
   variant=selected; const n=records.filter(r=>r.profile===profile&&r.variant===variant).length+1;
   const b=await launch();
   try{
    const page=await b.newPage();
    const result=await lighthouse(url,{onlyCategories:['performance','accessibility','best-practices','seo'],output:['json','html'],logLevel:'error'},profile==='desktop'?desktopConfig:undefined,page);
    const lhr=result.lhr;
    if(lhr.runtimeError)throw Error(JSON.stringify(lhr.runtimeError));
    const name=`${profile}-${variant}-${n}`;
    await fs.writeFile(path.join(out,name+'.json'),JSON.stringify(lhr,null,2));
    await fs.writeFile(path.join(out,name+'.html'),result.report[1]);
    const requests=lhr.audits['network-requests'].details.items;
    const record={profile,variant,n,chrome:await b.version(),lighthouse:lhr.lighthouseVersion,settings:lhr.configSettings,scores:Object.fromEntries(Object.entries(lhr.categories).map(([k,v])=>[k,100*v.score])),lcp:lhr.audits['largest-contentful-paint'].numericValue,tbt:lhr.audits['total-blocking-time'].numericValue,cls:lhr.audits['cumulative-layout-shift'].numericValue,transfer:requests.reduce((s,r)=>s+(r.transferSize||0),0),imageBytes:requests.filter(r=>r.resourceType==='Image').reduce((s,r)=>s+(r.transferSize||0),0),failed:requests.filter(r=>r.failed||r.statusCode>=400),accessibilityFailures:Object.values(lhr.audits).filter(a=>a.score===0&&lhr.categories.accessibility.auditRefs.some(x=>x.id===a.id)).map(a=>({id:a.id,details:a.details})),warnings:lhr.runWarnings};
    records.push(record);
    await fs.writeFile(path.join(out,'summary.json'),JSON.stringify({method:'Same localhost URL, same frozen catalog, fresh browser profile per sample, identical mobile/desktop Lighthouse defaults within each profile. Generated template comparison excludes Cloudflare edge-injected /4pvl/ scripts. Both variants use current four-hour static cache TTL; no unactivated cache savings are claimed.',records},null,2));
    console.log(name,JSON.stringify(record.scores),record.imageBytes);
   }finally{await b.close();}
  }
 }
 variant='after';
 const b=await launch();
 try{
  const page=await b.newPage();
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  const checks=[];
  for(const width of [390,1440]){
   await page.setViewport({width,height:844,deviceScaleFactor:1});
   await page.goto(url,{waitUntil:'networkidle0'});
   if(await page.$eval('#consent-overlay',e=>!e.hidden)) await page.click('#consent-reject');
   await page.screenshot({path:path.join(out,`after-${width}-top.png`)});
   for(let i=0;i<100;i++){
    const bottom=await page.evaluate(()=>scrollY+innerHeight>=document.documentElement.scrollHeight-1);
    if(bottom)break;
    await page.evaluate(()=>window.scrollBy(0,700));await new Promise(r=>setTimeout(r,150));
   }
   await page.waitForNetworkIdle({idleTime:500,timeout:15000});
   await page.evaluate(()=>window.scrollTo(0,0));
   await page.screenshot({path:path.join(out,`after-${width}-full.png`),fullPage:true});
   await (await page.$('.brand-grid')).screenshot({path:path.join(out,`after-${width}-brands.png`)});
   await (await page.$('.site-footer')).screenshot({path:path.join(out,`after-${width}-footer.png`)});
   const images=await page.$$eval('.brand-card-photo img,.guide-photo-card-image img',es=>es.map(e=>({alt:e.alt,src:e.currentSrc,loaded:e.complete&&e.naturalWidth>0,w:e.naturalWidth,h:e.naturalHeight})));
   checks.push({width,images,overflow:await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),pending:await page.$$eval('.home-card-photo-template',es=>es.length),guideBoxes:await page.$$eval('.guide-photo-card-image',es=>es.slice(0,4).map(e=>({width:e.clientWidth,height:e.clientHeight})))});
   await page.locator('#lens-search').fill('biofinity');
   await new Promise(r=>setTimeout(r,250));
   checks.at(-1).search=await page.$eval('#search-suggestions',e=>e.textContent);
  }
  variant='before';
  for(const width of [390,1440]){
   await page.setViewport({width,height:844,deviceScaleFactor:1});
   await page.goto(url,{waitUntil:'networkidle0'});
   if(await page.$eval('#consent-overlay',e=>!e.hidden)) await page.click('#consent-reject');
   await page.screenshot({path:path.join(out,`before-${width}-top.png`)});
  }
  await fs.writeFile(path.join(out,'visual-checks.json'),JSON.stringify({errors,checks},null,2));
 }finally{await b.close();}
}finally{server.close();}
