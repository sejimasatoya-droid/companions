// ルールブックアプリ（rulebook-app.com）の本をページ画像に撮る。瀬島が買った本を、ルールを確かめるために読む用。
// 使い方: RB_U=<メール> RB_P=<パスワード> BOOK=<book_id> OUT=<出力先> node rulebook_shots.js 52-60 129
// ログイン情報はリポジトリに書かない（瀬島に聞く）。画像はリポジトリに入れない。
// 使い方: node shots.js 52 74  → pages/p052.png ...
const { chromium } = require('playwright');
(async () => {
  const ranges = process.argv.slice(2).map(r => r.split("-").map(Number)); const want = []; for (const [a,z] of ranges) for (let n=a;n<=(z||a);n++) want.push(n);
  const b = await chromium.launch(); const p = await (await b.newContext({viewport:{width:1400,height:2000}, deviceScaleFactor:3})).newPage();
  await p.goto('https://rulebook-app.com/signin', {waitUntil:'networkidle'});
  await p.fill('input[type=text], input[type=email]', process.env.RB_U);
  await p.fill('input[type=password]', process.env.RB_P);
  await p.keyboard.press('Enter'); await p.waitForURL(u => !String(u).includes('signin'), {timeout:30000});
  await p.goto(`https://rulebook-app.com/books/${process.env.BOOK || 'book_r01mzv1a6ehveasddl62uhu3'}/reader`, {waitUntil:'networkidle'});
  for (let i=0;i<90;i++){ const t=await p.innerText('body'); if(!/MB \/ [\d.]+ MB/.test(t)) break; await p.waitForTimeout(4000);} 
  await p.waitForTimeout(2000);
  const items = p.locator('[class*="_sequential_"]');
  console.log('items', await items.count());
  for (const n of want) { if (require("fs").existsSync(`${process.env.OUT || "pages"}/p${String(n).padStart(3,"0")}.png`)) continue;
    const el = items.nth(n-1); await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(1500);
    await el.screenshot({path:`${process.env.OUT || "pages"}/p${String(n).padStart(3,'0')}.png`});
  }
  await b.close();
})();
