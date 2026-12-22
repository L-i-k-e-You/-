const { chromium } = require('playwright');
const fs = require('node:fs'),
  assert = require('node:assert/strict');
(async () => {
  const { preview } = await import('../preview.mjs');
  const { server, url } = await preview();
  let browser;
  try {
    browser = await chromium.launch({ channel: 'msedge', args: ['--disable-gpu'] });
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    await page.route('**/*', (r) => (r.request().url().startsWith(url) ? r.continue() : r.abort()));
    const client = await page.context().newCDPSession(page);
    await page.goto(url);
    await page.getByRole('heading', { name: '工作台' }).waitFor();
    await client.send('Emulation.setPageScaleFactor', { pageScaleFactor: 2 });
    const scale = await page.evaluate(() => visualViewport.scale);
    assert.equal(scale, 2);
    await page.screenshot({ path: '../output/F6/zoom-200.png' });
    await client.send('Emulation.setPageScaleFactor', { pageScaleFactor: 1 });
    async function contrast(selectors, focus = false) {
      return page.evaluate(
        ({ selectors, focus }) => {
          function luminance(color) {
            const rgb = color
              .match(/\d+/g)
              .slice(0, 3)
              .map((v) => +v / 255)
              .map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
            return rgb[0] * 0.2126 + rgb[1] * 0.7152 + rgb[2] * 0.0722;
          }
          return selectors.map((selector) => {
            let node = document.querySelector(selector),
              front = focus ? getComputedStyle(node).outlineColor : getComputedStyle(node).color;
            if (focus) node = node.parentElement;
            while (getComputedStyle(node).backgroundColor === 'rgba(0, 0, 0, 0)')
              node = node.parentElement;
            const back = getComputedStyle(node).backgroundColor,
              a = luminance(front),
              b = luminance(back);
            return {
              selector,
              front,
              back,
              ratio: +((Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)).toFixed(2),
            };
          });
        },
        { selectors, focus },
      );
    }
    const checks = await contrast([
      '.mode h2',
      '.mode p',
      '.yes',
      '.hero h2',
      '.source em',
      'aside [aria-current]',
      '.mode button',
    ]);
    await page.locator('.mode button').first().hover();
    checks.push(...(await contrast(['.mode button:hover'])));
    await page.goto(url + '#/reading');
    await page.locator('.paper mark').waitFor();
    checks.push(...(await contrast(['.paper', '.paper mark', '.paper button'])));
    const paper = page.locator('.paper button').first();
    await paper.hover();
    checks.push(...(await contrast(['.paper button:hover'])));
    await page.keyboard.press('Tab');
    await paper.focus();
    await page.waitForSelector('.paper button:focus-visible');
    const focus = await contrast(['.paper button:focus-visible'], true);
    await paper.click();
    checks.push(...(await contrast(['.paper.night', '.paper.night mark'])));
    await page.goto(url + '#/validation');
    await page.locator('.stepView .alert').waitFor();
    checks.push(
      ...(await contrast(['.stepView .alert', '.stepView button:disabled', '.steps .active'])),
    );
    await page.keyboard.press('Tab');
    await page.locator('.steps .active').focus();
    focus.push(...(await contrast(['.steps button:focus-visible'], true)));
    assert(focus.every((c) => c.ratio >= 3));
    console.log({ checks, focus });
    assert(checks.every((c) => c.ratio >= 4.5));
    const result = { scale, checks, focus };
    console.log('zoom + contrast passed');
    fs.writeFileSync('../output/F6/zoom.json', JSON.stringify(result, null, 2));
  } finally {
    await browser?.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
