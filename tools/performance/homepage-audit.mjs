// Read-only lab: same live URL and frozen HTML, image changes only in browser.
import fs from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import crypto from 'node:crypto';
import path from 'node:path';
import puppeteer from 'puppeteer-core';
import lighthouse from 'lighthouse';
import {defaultSettings} from 'lighthouse/core/config/constants.js';

const root = process.env.PROJECT_ROOT;
const out = path.join(root, 'lighthouse-results');
await fs.mkdir(out, {recursive:true});
const url = 'https://kontaktlinser.no/';
const launch = () => puppeteer.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
const capture = await launch();
let browserVersion;
try {
  browserVersion = await capture.version();
  const page = await capture.newPage();
  await page.setUserAgent(defaultSettings.emulatedUserAgent);
  const response = await page.goto(url, {waitUntil:'domcontentloaded',timeout:60000});
  if (!response || response.status() !== 200 || page.url() !== url) throw Error('Homepage unavailable');
  const html = await response.text();
  if (!html.includes('Kontaktlinser – finn din linse') || !html.includes('brand-grid')) throw Error('Not the homepage');
  await fs.writeFile(path.join(out,'before.html'), html);
} finally { await capture.close(); }
execFileSync('python3',[path.join(root,'tools/performance/homepage_candidate.py'),path.join(out,'before.html'),path.join(out,'after.html')]);
const pages={before:await fs.readFile(path.join(out,'before.html'),'utf8'),after:await fs.readFile(path.join(out,'after.html'),'utf8')};
const records=[];
// Alternate order; each sample gets a brand-new Chrome profile, cleared cache and storage.
for (const variant of ['before','after','after','before','before','after']) {
  const n=records.filter(r=>r.variant===variant).length+1;
  const browser=await launch();
  try {
    const page=await browser.newPage();
    const cdp=await page.createCDPSession();
    await cdp.send('Network.clearBrowserCache');
    await cdp.send('Network.clearBrowserCookies');
    await cdp.send('Storage.clearDataForOrigin',{origin:url,storageTypes:'all'});
    await page.setRequestInterception(true);
    let served=0;
    page.on('request', async request=>{
      if(request.isNavigationRequest()&&request.frame()===page.mainFrame()&&request.url()===url){
        served++;
        await request.respond({status:200,contentType:'text/html; charset=utf-8',headers:{'cache-control':'no-store'},body:pages[variant]});
      } else await request.continue();
    });
    const result=await lighthouse(url,{onlyCategories:['performance'],output:['json','html'],logLevel:'error',formFactor:'mobile',throttlingMethod:'simulate',disableStorageReset:false},undefined,page);
    if(!result || result.lhr.runtimeError || served===0) throw Error(JSON.stringify(result?.lhr.runtimeError || 'Override not served'));
    const lhr=result.lhr;
    await fs.writeFile(path.join(out,`${variant}-${n}.json`),JSON.stringify(lhr,null,2));
    await fs.writeFile(path.join(out,`${variant}-${n}.html`),result.report[1]);
    const requests=lhr.audits['network-requests'].details.items;
    const images=requests.filter(r=>r.resourceType==='Image');
    const failed=requests.filter(r=>r.failed || r.statusCode>=400).map(r=>({url:r.url,status:r.statusCode}));
    const summary={variant,n,score:lhr.categories.performance.score*100,settings:lhr.configSettings,browserVersion,lighthouseVersion:lhr.lighthouseVersion,
      lcp:lhr.audits['largest-contentful-paint'].numericValue,fcp:lhr.audits['first-contentful-paint'].numericValue,tbt:lhr.audits['total-blocking-time'].numericValue,cls:lhr.audits['cumulative-layout-shift'].numericValue,
      transferBytes:requests.reduce((n,r)=>n+(r.transferSize||0),0),imageBytes:images.reduce((n,r)=>n+(r.transferSize||0),0),images:images.map(r=>({url:r.url,bytes:r.transferSize})),failed,
      scripts:requests.filter(r=>r.resourceType==='Script').map(r=>r.url),runWarnings:lhr.runWarnings};
    records.push(summary);
    await fs.writeFile(path.join(out,'summary.json'),JSON.stringify({url,method:'Frozen live HTML overridden in browser at the original URL; same live subresources; no consent interaction; empty profile/cache per run. Document network latency is excluded in both variants; not a production timing guarantee.',hashes:Object.fromEntries(Object.entries(pages).map(([k,v])=>[k,crypto.createHash('sha256').update(v).digest('hex')])),records},null,2));
    console.log(JSON.stringify(summary));
  } finally {await browser.close();}
}
