const { chromium } = require('playwright'),
  fs = require('node:fs'),
  assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process'),
  crypto = require('node:crypto');
const name = 'run-' + crypto.randomBytes(16).toString('hex');
const dest = 'reports/ML02/check-cb0167bac3284ea7b015b165c9afbe45/' + name;
fs.mkdirSync(dest);
const runtime = 'runtime/venv/Scripts/python.exe';
const pipe = (cmd) =>
  JSON.parse(
    execFileSync(runtime, ['-I', '-B', 'tests/bridge.py', name, cmd], {
      encoding: 'utf8',
      windowsHide: true,
    }),
  );
const log = {
  name,
  at: new Date(),
  build: JSON.parse(fs.readFileSync('config/web.json')),
  events: [],
  bad: [],
  checks: [],
  pages: [],
};
const ok = (msg) => {
  console.log(msg);
  log.checks.push(msg);
};
const delay = (n) => new Promise((r) => setTimeout(r, n));
let browser,
  p,
  ctx,
  online = true,
  active = false;
const btn = (text, loc = p) => loc.getByRole('button', { name: text, exact: true });
const has = async (text) => p.getByText(text, { exact: false }).first().waitFor();
const shot = async (name) => p.screenshot({ path: dest + '/' + name + '.png', fullPage: true });
const path = async (x) => {
  await p.goto(log.url + '#/' + x);
  await p.locator('h1').waitFor();
};
async function open(route = 'home') {
  p = await ctx.newPage();
  p.setDefaultTimeout(5500);
  p.on('pageerror', (e) => log.bad.push(e.message));
  await path(route);
  await pair();
}
async function pair() {
  await p.getByLabel('10 位配对码').fill(pipe('open').code);
  await btn('打开工作台').click();
  await has('已连接');
  await p.locator('.bar').waitFor();
}
async function act(text, title = text) {
  await btn(text).click();
  await btn(title.startsWith('确认') ? title : '确认' + title, p.locator('dialog')).click();
  await p.locator('dialog').waitFor({ state: 'hidden' });
}
async function approve() {
  await path('settings');
  await p.getByRole('checkbox').check();
  await act('确认独占时段');
  await has('独占时段已确认');
}
async function main() {
  const start = Date.now();
  const state = pipe('start');
  active = true;
  log.coldMs = Date.now() - start;
  log.url = state.url;
  assert.equal(state.instance, pipe('start').instance);
  browser = await chromium.launch({
    channel: 'msedge',
    headless: true,
    args: ['--disable-gpu', '--disable-background-networking', '--no-first-run'],
  });
  log.browser = browser.version();
  ctx = await browser.newContext({ viewport: { width: 1440, height: 960 } });
  await ctx.route('**/*', (r) => {
    const u = r.request().url();
    if (!u.startsWith(log.url)) {
      log.bad.push('outside');
      return r.abort();
    }
    if (!online) return r.abort();
    return r.continue();
  });
  await open();
  await shot('home');
  await approve();
  await shot('settings');
  await path('handoff');
  await act('开始自检');
  await has('运行中');
  await path('monitor');
  await p.waitForFunction(() => document.querySelector('.track progress')?.value >= 3);
  const before = pipe('status');
  log.events.push(before);
  await p.close();
  assert.equal(ctx.pages().length, 0);
  await delay(1180);
  const after = pipe('status');
  log.events.push(after);
  assert(before.cursor < after.cursor && before.task === after.task);
  await open('handoff');
  await has(before.task);
  ok('M04 关掉全部网页后事件增加，重开仍是同一任务');
  await act('接管训练控制', '本人接管');
  await has('本人 · 当前窗口');
  await path('monitor');
  await act('暂停');
  await has('已暂停');
  await shot('monitor');
  await act('继续');
  await has('运行中');
  await path('handoff');
  await shot('handoff');
  await btn('立即让行', p.locator('header')).click();
  await has('已停可恢复');
  const stop = pipe('status');
  log.events.push(stop);
  assert(stop.verified && stop.durable > 0);
  await shot('yield');
  ok('M08/M10 接管、暂停、继续、让行与核验');
  await approve();
  await path('handoff');
  await act('从完整断点继续');
  await has('尝试 2');
  await has('运行中');
  await act('保存并退出');
  await has('已停可恢复');
  const saved = pipe('status');
  log.events.push(saved);
  assert(saved.verified && saved.durable >= stop.durable);
  await act('交还本地自主');
  await has('接管训练控制');
  ok('M10 保存退出，显式交还本地自主');
  await ctx.setOffline(true);
  await has('连接待核');
  assert(await btn('从完整断点继续').isDisabled());
  await ctx.setOffline(false);
  await has('已连接');
  await p.reload();
  await pair();
  await has(saved.task);
  ok('M07 离线禁写、自动重连、刷新重新配对');
  if (process.argv.includes('--full')) await allPages();
  const result = pipe('exit');
  active = false;
  await has('连接待核');
  assert(result.verified);
  await shot('offline');
  ok('M03 正式服务退出后保留最后记录并提示离线');
  assert.deepEqual(log.bad, []);
}
async function allPages() {
  const names =
    'home reading extraction profile evidence review samples datasets training monitor quantization lab versions settings experience/model experience/persona experience/rel validation handoff'.split(
      ' ',
    );
  const prior = p;
  await btn('全部接管').click();
  const other = await ctx.newPage();
  p = other;
  await path('handoff');
  await pair();
  await act('接管审核控制', '本人接管');
  await has('本人 · 当前窗口');
  p = prior;
  await has('控制版本已变');
  await btn('确认本人接管', p.locator('dialog')).click();
  await has('控制版本已变');
  p = other;
  await act('交还本地自主');
  await btn('接管审核控制').waitFor();
  p = prior;
  await other.close();
  ok('M08 仅接管审核后可单独交还，运行范围不变');
  await btn('收起提示').click();
  ok('M08 双窗口确认，拒绝接管前的旧弹窗');
  for (let i = 0; i < 19; i++) {
    const route = names[i];
    await path(route);
    await has('UI' + String(i + 1).padStart(2, '0') + ' ·');
    if (route === 'validation' || route === 'handoff') {
      const area = route === 'validation' ? 'main' : 'main pre';
      const evidence = await p.locator(area).first().innerText();
      for (const item of ['无模型小任务已验证','本人已确认 PDF 操作验收（1.0.1）','整体验收通过'])
        assert(evidence.includes(item), route + item);
      ok(route + ' M17/M22 与总状态');
    }
    const title = await p.locator('h1').innerText();
    await p.reload();
    await pair();
    assert.equal(await p.locator('h1').innerText(), title);
    assert(p.url().endsWith('#/' + route));
    assert((await p.locator('.bar').innerText()).includes(log.events[0].task.slice(0, 10)));
    assert((await p.locator('footer').innerText()).includes('ML01 整体验收通过'));
    assert((await p.locator('header').innerText()).includes('本地控制服务'));
    assert(!/演示场景|全部可用|切换场景|模拟通过/.test(await p.locator('body').innerText()));
    if (![1, 10, 14, 18, 19].includes(i + 1))
      assert((await p.locator('main .panel button:disabled').count()) >= 1, route);
    if (i === 17) {
      await has('V0–V7 均未执行');
      assert.equal(await p.locator('main .panel button').count(), 0);
    }
    if ([0, 8, 12, 14, 15, 16, 17].includes(i)) await shot('page-' + (i + 1));
    for (const width of [390, 1024, 1440]) {
      await p.setViewportSize({ width, height: 900 });
      const excess = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      assert(excess <= 1, route + ' width ' + width + ' overflow ' + excess);
      if (width === 390 && [0, 9, 13, 18].includes(i)) await shot('mobile-' + (i + 1));
    }
    log.pages.push({ id: i + 1, title, route, widths: [390, 1024, 1440], reload: true });
  }
  ok('M20 全部 19 页，390/1024/1440 宽度与业务禁用');
  await p.route(
    '**/api/v1/bootstrap',
    (r) =>
      r.fulfill({
        status: 401,
        contentType: 'application/json',
        body: JSON.stringify({ code: 'SESSION', detail: '配对已过期' }),
      }),
    { times: 1 },
  );
  await btn('重新读取').click();
  await p.getByLabel('10 位配对码').waitFor();
  assert.equal(await p.locator('.bar').count(), 0);
  await pair();
  await has('自主推进与交接中心');
  ok('M20 刷新全部页面，模拟过期响应后缓存清除与重新配对');
  await path('settings');
  let lost = 0;
  await p.route(
    '**/api/v1/commands',
    async (r) => {
      lost++;
      await r.fetch();
      await r.abort();
    },
    { times: 1 },
  );
  await p.getByRole('checkbox').check();
  await act('确认独占时段');
  await has('已查到原操作');
  assert.equal(lost, 1);
  await path('handoff');
  await act('从完整断点继续');
  await has('运行中');
  await ctx.setOffline(true);
  const started = Date.now();
  const stopped = pipe('yield');
  log.emergencyMs = Date.now() - started;
  assert(stopped.verified);
  log.events.push(stopped);
  await ctx.setOffline(false);
  await has('已停可恢复');
  ok('M05/M15 响应丢失查账，断网时用启动器让行');
  await approve();
  await path('handoff');
  await act('从完整断点继续');
  await has('运行中');
  await p.getByText('编号自检 · 已完成').waitFor({ timeout: 26000 });
  await path('monitor');
  await has('合计 5050');
  log.events.push(pipe('status'));
  assert(!(await p.locator('body').innerText()).includes('事件流曾有缺口'));
  await shot('complete');
  ok('M10 浏览器确认编号任务完成及合计 5050');
}
main()
  .catch(async (err) => {
    log.failed = err.message;
    console.error(err.message);
    if (p && !p.isClosed()) {
      console.error((await p.locator('body').innerText()).slice(-1050));
      if (!(await p.locator('input[type=password]').count())) await shot('failed');
    }
    console.error(log.bad);
    process.exitCode = 1;
  })
  .finally(async () => {
    if (active)
      try {
        pipe('exit');
      } catch {}
    await browser?.close();
    fs.writeFileSync(dest + '/ui.json', JSON.stringify(log, null, 2));
    console.log(dest);
  });

