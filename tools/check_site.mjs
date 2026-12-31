import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { chromium } from 'playwright';

const base = 'http://127.0.0.1:8767';
const output = await fs.mkdtemp(path.join(os.tmpdir(), 'fengli-homepage-qa-'));
const browser = await chromium.launch({headless:true,executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
const errors = [];
async function checkProjects(page, lang) {
  const projects = page.locator('#research-areas + #projects');
  assert.equal(await projects.locator('h2').innerText(), lang === 'zh' ? '科研项目' : 'Research projects');
  assert.equal(await page.locator('#projects + #selected').count(), 1);
  const entries = projects.locator('.project');
  assert.equal(await entries.count(), 4);
  const nsfc = await entries.first().innerText();
  assert.match(nsfc, lang === 'zh' ? /资助经费 30 万元/ : /CNY 300,000/);
  assert.doesNotMatch(nsfc, /项目编号|Grant No\.|\b\d{8}\b/i);
  assert.match(await entries.nth(1).innerText(), lang === 'zh' ? /杭州市软科学/ : /Hangzhou Soft Science/);
}
async function checkTimeline(page, lang) {
  const dates = page.locator('#education .timeline-date');
  assert.deepEqual(await dates.allInnerTexts(), [
    lang === 'zh' ? '2026.01 — 至今' : '2026.01 — present',
    '2020.09 — 2025.11',
    '2016.09 — 2020.07',
  ]);
  assert.ok(await dates.evaluateAll(items => items.every(el => {
    const range = document.createRange();
    range.selectNodeContents(el);
    return range.getBoundingClientRect().height <= parseFloat(getComputedStyle(el).lineHeight)
      && el.scrollWidth <= el.clientWidth;
  })), 'Education dates should fit on one line');
}
try {
  const context = await browser.newContext({viewport:{width:1440,height:1050}});
  await context.grantPermissions(['clipboard-read','clipboard-write'],{origin:base});
  const page = await context.newPage();
  page.on('pageerror',error=>errors.push(error.message));
  page.on('response',response=>{if(response.status()>=400 && response.url().startsWith(base)) errors.push(`${response.status()} ${response.url()}`);});
  await page.goto(base,{waitUntil:'networkidle'});
  assert.equal(await page.locator('h1').count(),1);
  await checkTimeline(page, 'en');
  await checkProjects(page, 'en');
  assert.ok(await page.getByRole('heading',{name:'About me',exact:true}).isVisible());
  assert.match(await page.locator('#about').innerText(), /26 published or accepted SCI-indexed articles.*first author on 11 and corresponding author on 3/);
  assert.match(await page.locator('#about').innerText(), /All 15 first- or corresponding-author articles.*JCR Q1/);
  assert.equal(await page.locator('.publication').count(),5);
  assert.equal(await page.locator('.cv-links, a[href*="assets/cv/"]').count(),0);
  assert.equal(await page.locator('a[href*="github.com/FonX1997"]').count(),0);
  assert.ok(await page.locator('.portrait').evaluate(image=>image.complete && image.naturalWidth>0));
  assert.ok(await page.locator('.institution-logo').evaluate(image=>image.complete && image.naturalWidth>0));
  await page.screenshot({path:path.join(output,'desktop-home.png'),fullPage:true});
  await page.screenshot({path:path.join(output,'desktop-home-first-screen.png')});
  await page.getByRole('button',{name:'切换为中文'}).click();
  assert.ok(await page.getByRole('heading',{name:'学术简介',exact:true}).isVisible());
  assert.match(await page.locator('#about').innerText(), /26 篇.*第一作者 11 篇、通讯作者 3 篇.*15 篇第一或通讯作者论文均为 JCR Q1/);
  await checkTimeline(page, 'zh');
  await checkProjects(page, 'zh');
  const metadata = JSON.parse(await fs.readFile(new URL('../data/publications.json',import.meta.url),'utf8'));
  async function checkFullCitations(records) {
    for (const paper of records) {
      const article = page.locator(`#paper-${paper.id}`);
      assert.equal(await article.locator('h3').innerText(),paper.title);
      if (paper.url) assert.equal(await article.locator('h3 a').getAttribute('href'), paper.url);
      if (paper.ccf) assert.ok((await article.locator('.publication-meta').innerText()).includes('CCF-'+paper.ccf));
      const names = await article.locator('.authors').innerText();
      for(const author of paper.authors) assert.ok(names.includes(`${author.given} ${author.family}`),`${paper.id}: missing author`);
      assert.ok(!names.includes('et al.'));
      const journal = await article.locator('.journal').innerText();
      for(const value of [paper.journal,String(paper.year),paper.volume,paper.number && "("+paper.number+")",paper.articleNumber,paper.pages?.replaceAll('-','–')].filter(Boolean)) assert.ok(journal.includes(value),`${paper.id}: missing ${value}`);
      assert.ok(journal.includes(`JCR ${paper.quartile}`));
      assert.ok(journal.includes(`IF ${paper.impact.toFixed(1)}`));
      if(paper.doi) {
        assert.ok((await article.locator('.publication-doi').innerText()).includes(paper.doi));
        assert.equal(await article.locator('.paper-button').getAttribute('href'),`https://doi.org/${paper.doi}`);
      } else {
        assert.equal(await article.locator('.publication-doi').count(),0);
      }
      if(paper.accepted) assert.ok(await article.locator('.badge.accepted').isVisible());
    }
  }
  await checkFullCitations(metadata.filter(p=>p.selected));
  assert.equal(await page.locator('.hero-art').count(),0);
  await page.locator('[data-nav="service"]').click();
  await page.waitForFunction(()=>document.querySelector('[data-nav="service"]').getAttribute('aria-current')==='location');
  await page.locator('[data-nav="home"]').click();
  await page.waitForFunction(()=>document.querySelector('[data-nav="home"]').getAttribute('aria-current')==='page');
  await page.locator('[data-nav="research"]').click();
  assert.equal(await page.locator('html').getAttribute('lang'),'zh');
  assert.equal(await page.locator('#projects, .project').count(),0);
  assert.equal(await page.locator('.research-direction').count(),3);
  assert.equal(await page.locator('a[href*="github.com/FonX1997"]').count(),0);
  assert.equal(await page.locator('.cv-links, a[href*="assets/cv/"]').count(),0);
  await page.screenshot({path:path.join(output,'desktop-research-zh.png'),fullPage:true});
  await page.locator('[data-nav="publications"]').click();
  assert.equal(await page.locator('#publication-list .publication').count(),15);
  assert.equal(await page.locator('#paper-qst').count(),0);
  assert.equal(await page.locator('a[href*="github.com/FonX1997"]').count(),0);
  assert.equal(await page.locator('.cv-links, a[href*="assets/cv/"]').count(),0);
  await checkFullCitations(metadata);
  const coauthors = JSON.parse(await fs.readFile(new URL('../data/coauthored_publications.json',import.meta.url),'utf8'));
  for (const paper of coauthors) {
    assert.ok(!metadata.some(p => p.doi === paper.doi), paper.id + ' should only count toward the SCI total');
    assert.equal(await page.locator('#paper-' + paper.id).count(),0);
  }
  const mpc = page.locator('#paper-cep-mpc');
  assert.match(await mpc.locator('.authors').innerText(), /Jiahang Li, Zhuo Wang, Feng Li\*, Ruigang Wang, Haoying Pang/);
  assert.equal(await mpc.locator('.role').innerText(), '通讯作者');
  assert.equal(await mpc.locator('.badge.accepted').innerText(), '已录用');
  assert.match(await mpc.locator('.journal').innerText(), /2026\. \(JCR Q1, IF 5\.3\)/);
  assert.match(await page.locator('#paper-cep .journal').innerText(), /2025, 163: 106405\. \(JCR Q1, IF 5\.4\)/);
  assert.match(await page.locator('.page-intro').first().innerText(), /SCI 期刊论文 26 篇/);
  assert.equal(await page.locator('a[href*="11826073"], a[href*="3760127"]').count(),0);
  assert.match(await page.locator('#paper-nld .journal').innerText(), /Nonlinear Dynamics, 2025, 113\(14\): 18399–18411\. \(JCR Q1, IF 5\.2\)/);
  assert.match(await page.locator('#paper-tim .journal').innerText(), /72, Art\. 9511010, pp\. 1–10/);
  assert.match(await page.locator('#paper-tsmcs .journal').innerText(), /56\(12\): 7769–7786/);
  assert.match(await page.locator('.publication-summary').innerText(), /JCR Q1 论文 15 篇/);
  assert.match(await page.locator('.metric-note').innerText(), /首次在线发表.*最高分区/);
  assert.match(await page.locator('#paper-aqt .metrics').innerText(), /JCR Q1, IF 4\.4/);
  const search = page.locator('#publication-search');
  await search.fill('Prism Optics');
  assert.equal(await page.locator('#publication-list .publication:visible').count(),1);
  assert.ok(await mpc.isVisible());
  await search.fill('ANEU-TCN');
  assert.equal(await page.locator('#publication-list .publication:visible').count(),1);
  assert.equal(await page.locator('#publication-count').innerText(),'共 1 篇');
  await search.fill('');
  await page.locator('#publication-year').selectOption('2025');
  assert.equal(await page.locator('#publication-list .publication:visible').count(),3);
  await page.locator('#publication-year').selectOption('2027');
  assert.equal(await page.locator('#publication-list .publication:visible').count(),1);
  await page.locator('#publication-year').selectOption('all');
  await search.fill('no-such-publication');
  assert.ok(await page.locator('#no-results').isVisible());
  await search.fill('');
  const papers = await page.evaluate(()=>window.PUBLICATIONS);
  for(const paper of papers){
    await page.locator(`[data-bibtex="${paper.id}"]`).click();
    assert.ok(await page.locator('#bibtex-dialog').isVisible());
    const text = await page.locator('#bibtex-code').innerText();
    assert.ok(text.includes(paper.title));
    if(paper.doi) assert.ok(text.includes(paper.doi));
    if(paper.accepted) assert.ok(text.includes('Accepted for publication'));
    if(paper.id==='scis'){
      await page.locator('#copy-bibtex').click();
      await page.waitForFunction(()=>document.querySelector('#copy-status').textContent.includes('已复制'));
      assert.ok((await page.evaluate(()=>navigator.clipboard.readText())).includes('10.1360/s11432-026-5050-y'));
    }
    await page.keyboard.press('Escape');
    assert.equal(await page.locator('#bibtex-dialog').isVisible(),false);
  }
  await page.getByRole('button',{name:'Read in English'}).click();
  assert.equal(await mpc.locator('.badge.accepted').innerText(), 'Accepted');
  assert.equal(await mpc.locator('.role').innerText(), 'Corresponding author');
  assert.equal(await page.locator('#publication-count').innerText(),'15 papers');
  assert.match(await page.locator('.publication-summary').innerText(), /15 JCR Q1 papers/);
  assert.match(await page.locator('.page-intro').first().innerText(), /26 SCI-indexed journal articles published or accepted/);
  assert.match(await page.locator('.metric-note').innerText(), /first online publication.*highest quartile/);
  await page.evaluate(()=>{document.documentElement.style.scrollBehavior='auto';window.scrollTo(0,0);document.activeElement?.blur();});
  await page.waitForFunction(()=>scrollY===0);
  await page.screenshot({path:path.join(output,'desktop-publications.png'),fullPage:true});
  const mobile = await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1});
  const phone = await mobile.newPage();
  phone.on('pageerror',error=>errors.push(error.message));
  for(const filename of ['index.html','research.html','publications.html']){
    await phone.goto(`${base}/${filename}`,{waitUntil:'networkidle'});
    await phone.getByRole('button',{name:'切换为中文'}).click();
    assert.ok(await phone.locator('.institution-logo').evaluate(image=>image.complete && image.naturalWidth>0));
    const bounds = await phone.evaluate(()=>({width:document.documentElement.scrollWidth,viewport:innerWidth}));
    assert.ok(bounds.width<=bounds.viewport,JSON.stringify({filename,...bounds}));
    await phone.screenshot({path:path.join(output,`mobile-${filename.replace('.html','')}.png`),fullPage:true});
    if(filename==='index.html') await phone.screenshot({path:path.join(output,'mobile-home-first-screen.png')});
  }
  for(const width of [320,768,1024]){
    await phone.setViewportSize({width,height:900});
    for(const filename of ['index.html','research.html','publications.html']){
      await phone.goto(`${base}/${filename}`,{waitUntil:'networkidle'});
      for(const lang of ['en','zh']){
        await phone.locator(`[data-set-language="${lang}"]`).click();
        if (filename === 'index.html') {
          await checkTimeline(phone, lang);
          await checkProjects(phone, lang);
        }
        const bounds = await phone.evaluate(()=>({width:document.documentElement.scrollWidth,viewport:innerWidth}));
        assert.ok(bounds.width<=bounds.viewport,JSON.stringify({filename,lang,...bounds}));
      }
    }
  }
  for(const filename of ['assets/bibtex/Feng-Li-publications.bib']){
    const response = await context.request.get(`${base}/${filename}`);
    assert.equal(response.status(),200);
  }
  for(const filename of ['assets/cv/Feng-Li-CV.pdf','assets/cv/李峰-中文简历.pdf']){
    const response = await context.request.get(`${base}/${filename}`);
    assert.equal(response.status(),404);
  }
  assert.deepEqual(errors,[]);
  const results = {passed:true,pages:3,publications:papers.length,fullCitations:true,bibtexDialogsChecked:papers.length,acceptedPapers:papers.filter(p=>p.accepted).length,clipboard:true,languagePersistence:true,searchAndYearFilters:true,serviceNavigation:true,mobileOverflow:false,screenshots:output};
  await fs.writeFile(new URL('./qa-results.json',import.meta.url),JSON.stringify(results,null,2));
  console.log(JSON.stringify(results));
} finally { await browser.close(); }
