// Run against the self-contained offline preview; never opens shop links.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
 const browser = await chromium.launch({executablePath:process.env.ANNUAL_CHROME, headless:true,args:['--no-sandbox']});
 const report = {screens:[], interactions:[], errors:[]};
 for (const width of [1440,390,320]) {
   const context = await browser.newContext({viewport:{width,height:1000},deviceScaleFactor:1});
   const page = await context.newPage();
   page.on('pageerror', e=>report.errors.push(e.message));
   await page.route('http**', route=>route.abort());
   await page.goto(process.env.ANNUAL_PREVIEW_URL || 'file:///tmp/kontaktlinser-arskostnad.html');
   await page.evaluate(()=>document.fonts.ready);
   const widget=page.locator('[data-annual-cost]');
   await widget.scrollIntoViewIfNeeded();
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
   if (overflow) throw Error('Overflow at '+width);
   if (!(await widget.innerText()).includes('7 675,50 kr')) throw Error('Initial price');
   await widget.screenshot({path:`/tmp/annual-cost-${width}.png`});
   if(width===1440) {
     await page.screenshot({path:'/tmp/annual-cost-desktop-page.png',fullPage:true});
     await page.screenshot({path:'/tmp/annual-cost-desktop-context.png'});
   }
   if(width===390) await page.screenshot({path:'/tmp/annual-cost-mobile-page.png',fullPage:true});
   await widget.locator('summary').click();
   await widget.locator('[data-annual-mode]').selectOption('same');
   if (!(await widget.innerText()).includes('6 907,95 kr')) throw Error('Shared prescription rounding');
   await widget.locator('[data-annual-mode]').selectOption('one');
   if (!(await widget.innerText()).includes('3 837,75 kr')) throw Error('One eye rounding');
   await widget.locator('[data-annual-days]').selectOption('3');
   if (!(await widget.innerText()).includes('1 535,10 kr')) throw Error('Part-time calculation');
   await widget.locator('[data-annual-shipping]').selectOption('1');
   if (!(await widget.innerText()).includes('Med frakt ved ett samlet kjøp')) throw Error('Shipping label');
   await widget.locator('[data-annual-mode]').selectOption('different');
   await widget.locator('[data-annual-days]').selectOption('7');
   await widget.locator('[data-annual-shipping]').selectOption('0');
   if(width===1440 || width===390) await widget.screenshot({path:`/tmp/annual-cost-${width}-expanded.png`});
   const finalOverflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
   if(finalOverflow) throw Error('Expanded overflow');
   report.screens.push({width,overflow:false,expandedOverflow:false});
   report.interactions.push({width,shared:true,oneEye:true,partTime:true,shipping:true});
   await context.close();
 }
 const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:900}});
 const page=await nojs.newPage(); await page.route('http**',route=>route.abort());
 await page.goto(process.env.ANNUAL_PREVIEW_URL || 'file:///tmp/kontaktlinser-arskostnad.html');
 if(!(await page.locator('[data-annual-cost]').innerText()).includes('7 675,50 kr')) throw Error('No-JS default missing');
 await page.locator('.annual-cost-details summary').click();
 if(!await page.locator('.annual-cost-table').isVisible()) throw Error('No-JS details');
 if(await page.locator('.annual-cost-controls').isVisible()) throw Error('Dead no-JS controls');
 report.noJavaScript={defaultPrice:true,expandableCalculation:true,noDeadControls:true};
 await nojs.close(); await browser.close();
 fs.writeFileSync('/tmp/annual-browser-checks.json',JSON.stringify(report,null,2));
 console.log(JSON.stringify(report));
 if(report.errors.length) process.exitCode=1;
})();
