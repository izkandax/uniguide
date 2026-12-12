// UniGuide e-Panduan scraper — run through the Playwright MCP `browser_run_code` tool
// after `browser_navigate` to:
//   https://online.mohe.gov.my/epanduan/ProgramPengajian/kategoriCalon/A?jenprog=spm
// Then dump the result with `browser_evaluate`:
//   () => JSON.parse(localStorage.getItem('uniguide_all'))   (filename: data/raw_scrape.json)
// and run `python scraper/parse_raw.py`.
async (page) => {
  // 1) Filter: IPTA = UiTM (UE), Peringkat Pengajian = Diploma (4), then "Cari"
  await page.evaluate(() => {
    for (const [n, v] of [['carianIPTA[]', 'UE'], ['peringkatPengajian[]', '4']]) {
      const i = document.querySelector(`input[name="${n}"][value="${v}"]`);
      i.checked = true; i.dispatchEvent(new Event('change', { bubbles: true }));
    }
  });
  await page.waitForTimeout(1500);
  await Promise.all([page.waitForLoadState('load'), page.getByRole('button', { name: /Cari/ }).first().click()]);
  await page.waitForTimeout(2500);
  const total = Number((await page.innerText('body')).match(/daripada (\d+) carian/)[1]);
  const pages = Math.ceil(total / 10);

  // 2) Each page: click every "Syarat" button, read Syarat Am + (AJAX-loaded) Syarat Khas tabs
  const all = {}; const skipped = [];
  for (let p = 1; p <= pages; p++) {
    if (p > 1) { await page.goto(`https://online.mohe.gov.my/epanduan/ProgramPengajian/kategoriCalon/A?page=${p}`, { waitUntil: 'load' }); await page.waitForTimeout(1500); }
    const cards = await page.evaluate(() => [...document.querySelectorAll('a[href*="modalSyarat"]')].map(a => {
      let c = a; while (c && !(c.innerText || '').includes('KOD PROGRAM')) c = c.parentElement;
      return { code: a.href.split('/').pop(), cardText: c ? c.innerText : '' };
    }));
    for (const card of cards) {
      for (let attempt = 1; attempt <= 2; attempt++) {
        try {
          await page.keyboard.press('Escape');
          const btn = page.locator(`a[href$="/modalSyarat/A/${card.code}"]`).first();
          await btn.scrollIntoViewIfNeeded(); await btn.click();
          await page.locator('#subjek_' + card.code).waitFor({ state: 'visible', timeout: 8000 });
          await page.waitForFunction(c => document.querySelector('#syarat-Khas-' + c + ' .contentLoad li'), card.code, { timeout: 15000 });
          const d = await page.evaluate(c => ({
            amItems: [...document.querySelectorAll('#syarat-am-' + c + ' li')].map(li => li.innerText.replace(/\s+/g, ' ').trim()),
            khasHtml: document.querySelector('#syarat-Khas-' + c + ' .contentLoad').innerHTML.replace(/\s+/g, ' ').trim(),
          }), card.code);
          all[card.code] = { code: card.code, page: p, cardText: card.cardText, ...d };
          await page.keyboard.press('Escape'); await page.waitForTimeout(300);
          break;
        } catch (e) {
          if (attempt === 2) skipped.push({ code: card.code, page: p, error: String(e).slice(0, 200) });
        }
      }
    }
  }
  await page.evaluate(([a, s]) => { localStorage.setItem('uniguide_all', JSON.stringify(a)); localStorage.setItem('uniguide_skipped', JSON.stringify(s)); }, [all, skipped]);
  return { total, saved: Object.keys(all).length, skipped };
}
