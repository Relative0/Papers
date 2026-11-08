const {chromium}=require('C:/Users/brian/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs=require('fs'),path=require('path'),assert=require('assert');
const root=__dirname,base='http://127.0.0.1:4339';
const lessons=JSON.parse(fs.readFileSync(path.join(root,'site/src/data/observable-answers-course.json'),'utf8'));
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const page=await browser.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const reports=[];
 for(const width of [1280,390]){
  await page.setViewportSize({width,height:900});
  const routes=['/learn/','/learn/observable-answers/',...lessons.map(l=>'/learn/observable-answers/'+l.id+'/'),'/observable-answers/','/papers/','/manuscripts-html/observable-answers/'];
  for(const route of routes){
   const res=await page.goto(base+route,{waitUntil:'networkidle'});assert.equal(res.status(),200,route);
   const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2);assert(!overflow,`${width}px overflow ${route}`);
   if(route.includes('/learn/observable-answers/0')){
    assert.equal(await page.locator('details').count(),1);
    await page.locator('summary').click();assert(await page.locator('details').evaluate(el=>el.open));
   }
   const key=route.split('/').filter(Boolean).pop()||'home';
   if(route!='/papers/'&&route!='/learn/')await page.screenshot({path:path.join(root,`screen-${width}-${key}.png`),fullPage:true});
   reports.push({width,route,status:res.status(),overflow});
  }
 }
 await page.goto(base+'/learn/observable-answers/03-ask-in-order/',{waitUntil:'networkidle'});
 for(const a of ['0','1'])for(const d0 of ['0','1'])for(const d1 of ['0','1']){
  await page.locator('#address-demo button[type=reset]').click();
  await page.locator('select[name=a]').selectOption(a);await page.locator('select[name=d0]').selectOption(d0);await page.locator('select[name=d1]').selectOption(d1);
  const step=page.locator('#address-step');await step.focus();await page.keyboard.press('Enter');
  assert((await page.locator('#address-trace').innerText()).includes('Cost 1'));
  await step.click();assert((await page.locator('#address-trace').innerText()).includes(`Answer ${a==='0'?d0:d1}.`));assert(await step.isDisabled());
 }
 await page.goto(base+'/manuscripts-html/observable-answers/',{waitUntil:'networkidle'});
 assert.equal(await page.locator('math').count(),148);
 const shapes=await page.locator('mtable.array').evaluateAll(ts=>ts.map(t=>[...t.children].filter(r=>r.tagName.toLowerCase()==='mtr').map(r=>r.children.length)));
 assert.deepEqual(shapes,[[2,2],[2,2],[2,2]]);
 await page.locator('h3.sectionHead').nth(5).scrollIntoViewIfNeeded();await page.screenshot({path:path.join(root,'reader-frames-final.png')});
 const broken=[];
 const hrefs=await page.locator('a[href]').evaluateAll(as=>as.map(a=>a.getAttribute('href')));
 for(const href of hrefs){if(href.startsWith('#')){if(!await page.locator(`[id="${href.slice(1)}"]`).count())broken.push(href);}}
 assert.deepEqual(broken,[]);assert.deepEqual(errors,[]);
 fs.writeFileSync(path.join(root,'browser-results.json'),JSON.stringify({status:'PASS',routes:reports,address_inputs:8,math_expressions:148,matrix_shapes:shapes,broken_reader_fragments:broken,page_errors:errors},null,2));
 await browser.close();console.log('PASS: desktop/mobile routes, no horizontal overflow, answer reveals, all 8 address inputs and reader fragments');
})().catch(e=>{console.error(e);process.exit(1)});



