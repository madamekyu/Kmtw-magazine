// Render the 1200x630 link-preview image of each page that has a "card" in tools/seo.json.
// Usage (repo root): node tools/share_card.js   (needs Playwright)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const cfg = JSON.parse(fs.readFileSync('tools/seo.json', 'utf8'));
const uri = p => 'data:image/jpeg;base64,' + fs.readFileSync(p.slice(1)).toString('base64');
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const side = ([img, name, place]) => `<figure><img src="${uri(img)}"><b>${esc(name)} <i>${esc(place)}</i></b></figure>`;
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  for (const { card, image } of Object.values(cfg.pages)) {
    if (!card) continue;
    await page.setContent(`<!DOCTYPE html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,900;1,400;1,900&family=IBM+Plex+Sans+KR:wght@500&display=block" rel="stylesheet">
<style>*{box-sizing:border-box}body{margin:0;width:1200px;height:630px;background:#F4F1EA;color:#141414;display:grid;grid-template-rows:76px 1fr 38px;font-family:"Playfair Display",serif}
h1{margin:0;font:900 38px/76px "Playfair Display",serif;text-align:center}
main{display:grid;grid-template-columns:1fr 1fr;gap:10px;position:relative;min-height:0}
figure{margin:0;position:relative;min-height:0}img{width:100%;height:100%;object-fit:cover;display:block}
b{position:absolute;left:24px;bottom:24px;background:#111;color:#fff;font:900 42px/1 "Playfair Display",serif;padding:12px 18px 16px}i{font:italic 400 28px/1 "Playfair Display",serif}
.vs{position:absolute;left:50%;top:50%;width:112px;height:112px;margin:-56px;border-radius:50%;background:${card.color};color:#fff;font:italic 900 46px/104px "Playfair Display",serif;text-align:center}
p{margin:0;font:500 15px/38px "IBM Plex Sans KR",sans-serif;text-align:center;color:#5b5852}</style>
<h1>${esc(cfg.name)}</h1><main>${side(card.left)}${side(card.right)}<div class="vs">vs</div></main><p>${esc(card.credit)}</p>`, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    fs.mkdirSync(path.dirname(image.slice(1)), { recursive: true });
    await page.screenshot({ path: image.slice(1), type: 'jpeg', quality: 88 });
    console.log('rendered', image);
  }
  await browser.close();
})();
