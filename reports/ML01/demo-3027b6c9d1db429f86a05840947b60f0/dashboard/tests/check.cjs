const { chromium } = require('playwright'),
  fs = require('fs'),
  assert = require('node:assert/strict');
const stage = process.argv[2] || 'F6',
  out = '../output/' + stage;
assert(/^F[56]$/.test(stage));
fs.mkdirSync(out, { recursive: true });
(async () => {
  const { preview } = await import('../preview.mjs');
  const { server, url } = await preview();
  const log = [],
    bad = [],
    requests = new Set();
  let browser;
  try {
    browser = await chromium.launch({
      channel: 'msedge',
      headless: true,
      args: ['--disable-gpu', '--disable-background-networking'],
    });
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    await context.route('**/*', (r) => {
      const u = r.request().url();
      if (
        !u.startsWith(url) ||
        r.request().method() !== 'GET' ||
        !['document', 'image', 'script', 'stylesheet', 'font'].includes(r.request().resourceType()) &&
          !(u === url + 'book.png' && r.request().resourceType() === 'other')
      ) {
        bad.push(r.request().method()+' '+r.request().resourceType()+' '+u);
        return r.abort();
      }
      requests.add(u.slice(url.length));
      return r.continue();
    });
    const p = await context.newPage();
    global.current = p;
    p.setDefaultTimeout(5500);
    p.on('pageerror', (e) => {
      bad.push(e.message);
      console.error(e.message);
    });
    p.on('console', (m) => {
      if (m.type() === 'error') bad.push(m.text());
    });
    const btn = (name, scope = p) => scope.getByRole('button', { name, exact: true }),
      click = async (name) => btn(name).click(),
      has = async (s) => p.getByText(s, { exact: false }).first().waitFor({ state: 'visible' }),
      txt = () => p.locator('body').innerText();
    const route = async (path) => {
      await p.goto(url + '#/' + path);
      await p.waitForURL('**/#/' + path);
      await p.locator('h1').waitFor();
    };
    const scene = async (s) => {
      await p.getByLabel('演示场景').selectOption({ label: s });
      await p.waitForTimeout(70);
    };
    const snap = async (name) => {
      await p.waitForTimeout(160);
      await p.screenshot({ path: out + '/' + name + '.png', fullPage: true });
    };
    const ok = (s) => {
      log.push(s);
      console.log(s);
    };
    const size = async (w, h) => {
      await p.setViewportSize({ width: w, height: h });
      await p.waitForTimeout(100);
    };
    const fits = async () =>
      assert.ok(
        await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1),
        'overflow ' + p.url(),
      );
    await route('home');
    await snap('01-home');
    if (stage === 'F6') {
      await route('monitor');
      await p.reload();
      await has('未连接真实服务');
      assert.match(await txt(), /等待独占时段|无运行任务/);
      await scene('等待时段');
      await click('工作台');
      await p.goBack();
      await p.waitForURL('**/#/monitor');
      assert.equal(await p.evaluate(() => localStorage.length + sessionStorage.length), 0);
      ok('C01 来源、深链、刷新、后退、安全初态与存储');
      await click('演示接管');
      await snap('02-control');
      await click('确认接管');
      await has('资源安排未确认');
      await click('系统设置');
      await click('模拟协作恢复');
      assert.equal(await p.locator('.owner').innerText(), '本人');
      await snap('03-settings');
      await scene('快照过期');
      await has('最后记录');
      assert(await btn('演示让行').isDisabled());
      await scene('审核冲突');
      await click('审核中心');
      await p.getByText('记录员', { exact: true }).click();
      await p.locator('textarea').fill('虚构依据');
      assert(await btn('提交独立判断').isDisabled());
      await click('核对差异后重新判断');
      assert.equal(await p.locator('textarea').inputValue(), '虚构依据');
      await click('重置演示');
      await click('放弃草稿并重置');
      ok('C02 接管、时段未知、协作恢复、快照过期、旧修订拒绝与草稿保留');
      await scene('训练中');
      await click('训练监控');
      await click('演示接管');
      await click('确认接管');
      await snap('04-monitor');
      await click('保存并暂停');
      await click('确认演示暂停');
      await has('已暂停');
      await has('显存仍占用');
      await click('立即让行');
      await click('核对释放回执');
      await has('已让行，等待资源');
      await snap('05-released');
      await click('关闭');
      await click('申请恢复');
      await click('确认演示恢复');
      await has('T04 / 2');
      await scene('释放待核');
      await click('演示让行');
      await click('核对释放回执');
      await has('缺少文件锁');
      await snap('06-pending');
      await click('关闭');
      assert(await btn('演示让行').isDisabled());
      await scene('请求失联');
      await click('演示让行');
      await has('未确认请求是否送达');
      await click('关闭');
      assert(await btn('演示让行').isDisabled());
      ok('C03 暂停、已释放、恢复、缺锁回执、失联不重发');
      await scene('等待时段');
      await click('工作台');
      await p.locator('.queue>button').first().click();
      await has('我的独立判断');
      assert(!(await p.locator('main').innerHTML()).includes('当事人明确表示'));
      await snap('07-blind');
      await p.getByText('记录员', { exact: true }).click();
      await p.locator('textarea').fill('虚构旁注的署名为记录员');
      await click('提交独立判断');
      await has('候选意见');
      await snap('08-reveal');
      await click('本人接管');
      await click('确认接管');
      await p.getByLabel('裁决理由').fill('需要复核');
      await click('保存本人裁决');
      await click('工作台');
      await has('保留争议');
      await p
        .locator('.bottom')
        .getByRole('button', { name: /交接摘要/ })
        .click();
      await snap('09-summary');
      await has('r2');
      await click('关闭');
      ok('C04 盲审、锁定、揭示、本人裁决、工作台待决与脱敏摘要');
      await scene('事件缺口');
      await click('训练监控');
      await click('数据表');
      assert.equal(await p.locator('tbody tr').count(), 72);
      await has('事件缺失');
      assert.equal(await p.locator('td').getByText('99', { exact: true }).count(), 0);
      await click('曲线');
      await p.locator('button.entry').nth(1).click();
      await snap('10-gap');
      ok('C05 重复、乱序、过期快照过滤，72 个步位含缺号');
    }

    await require('./' + stage + '.cjs')({
      p,
      context,
      btn,
      click,
      has,
      txt,
      route,
      scene,
      snap,
      size,
      fits,
      ok,
      url,
      assert,
    });
    for (const [w, h] of [
      [1366, 768],
      [1024, 768],
      [390, 844],
      [720, 450],
    ]) {
      await size(w, h);
      await scene('训练中');
      for (const path of ['home', 'monitor', 'settings', 'review']) {
        await route(path);
        await fits();
        if (w === 390) await snap('narrow-' + path);
      }
    }
    await p.keyboard.press('Tab');
    await btn('演示接管').focus();
    await p.keyboard.press('Enter');
    await has('确认接管');
    await p.keyboard.press('Escape');
    assert(await btn('演示接管').evaluate((el) => el === document.activeElement));
    ok('F1 1366、1024、390、720 宽度四页无整页横溢，键盘关闭后焦点返回');
    assert.deepEqual(bad, []);
    ok('请求仅限自有静态资源，无页面异常');
  } catch (e) {
    if (global.current) console.log((await global.current.locator('body').innerText()).slice(-550), bad);
    log.push('FAIL ' + e);
    throw e;
  } finally {
    const result = {
      stage,
      build: fs.readFileSync('dist/index.html', 'utf8').match(/assets\/index-[\w-]+\.js/)?.[0],
      time: new Date(),
      browser: browser?.version(),
      playwright: require('playwright/package.json').version,
      log,
      requests: [...requests],
      bad,
    };
    fs.appendFileSync(out + '/runs.jsonl', JSON.stringify(result) + '\n');
    await browser?.close();
    server.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
