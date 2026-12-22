const { chromium } = require('playwright');
const fs = require('node:fs');
const { pathToFileURL } = require('node:url');
const assert = require('node:assert/strict');
(async () => {
  const root = '../output/F6/';
  const browser = await chromium.launch({
    channel: 'msedge',
    args: ['--disable-gpu', '--disable-background-networking'],
  });
  try {
    const p = await browser.newPage();
    const base = pathToFileURL(root).href,
      errors = [];
    p.on('console', (m) => {
      if (m.type() === 'error') errors.push(m.text());
    });
    await p.route('**/*', (r) => (r.request().url().startsWith(base) ? r.continue() : r.abort()));
    await p.goto(pathToFileURL(root + '页面复核_v1.1.html').href);
    const images = await p.evaluate(() => [...document.images].map((im) => im.naturalWidth));
    assert.equal(images.length, 19);
    assert(images.every((v) => v === 1440));
    const files = await p.evaluate(() => [
      ...new Set([...document.links].map((x) => x.getAttribute('href'))),
    ]);
    assert.equal(files.length, 53);
    for (const f of files) {
      assert(/^[a-zA-Z0-9-]+[.]png$/.test(f));
      const buf = fs.readFileSync(root + f);
      assert.equal(buf.readUInt32BE(16), f.startsWith('v390') || f === 'dark-reading.png' ? 390 : 1440);
    }
    for (const width of [1440, 390]) {
      await p.setViewportSize({ width, height: 900 });
      assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    }
    assert.deepEqual(errors, []);
    const record = { time: new Date(), images: images.length, linkedFiles: files.length, errors };
    fs.writeFileSync(root + 'index-check.json', JSON.stringify(record, null, 2));
    console.log(record);
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
