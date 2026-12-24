// Edge + actual ML01 loopback. No production instance or F6 output path.
const { chromium } = require('playwright'),
  assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process'),
  crypto = require('node:crypto'),
  fs = require('node:fs');
const id = () => crypto.randomBytes(16).toString('hex');
const dest = 'reports/ML02/browser-' + id();
fs.mkdirSync(dest);
console.log(dest);
const pipe = (name, cmd) =>
  JSON.parse(
    execFileSync(
      'runtime/venv/Scripts/python.exe',
      ['-I', '-B', name.startsWith('d1-') ? 'tests/d1_fixture.py' : 'tests/bridge.py', name, cmd],
      { encoding: 'utf8', windowsHide: true },
    ),
  );
const log = {
  front: JSON.parse(fs.readFileSync('config/web.json')),
  at: new Date(),
  checks: [],
  errors: [],
  routes: [],
  writes: [],
  receipt: null,
};
const routes =
  'home reading extraction profile evidence review samples datasets training monitor quantization lab versions settings experience/model experience/persona experience/rel validation handoff'.split(
    ' ',
  );
const ok = (message) => {
  console.log(message);
  log.checks.push(message);
};
let browser,
  ctx,
  p,
  name,
  url,
  active = false,
  demo,
  offline = false,
  last,
  snapshots = 0;
const btn = (text, loc = p) => loc.getByRole('button', { name: text, exact: true });
const has = (text, loc = p) => loc.getByText(text, { exact: false }).first().waitFor();
const shot = (key) => p.screenshot({ path: dest + '/' + key + '.png', fullPage: true });
const tech = () => p.getByTestId('technical');
async function route(n) {
  await p.goto(url + '#/' + routes[n - 1]);
  await has('UI' + String(n).padStart(2, '0') + ' ·');
}
async function action(text, confirm = text) {
  await btn(text).click();
  await btn(confirm.startsWith('确认') ? confirm : '确认' + confirm, p.locator('dialog')).click();
  await p.locator('dialog').waitFor({ state: 'hidden' });
}
async function open(n, opts = {}) {
  p = await ctx.newPage();
  p.setDefaultTimeout(8000);
  p.on('pageerror', (e) => log.errors.push(e.message));
  if (opts.setup) await opts.setup(p);
  await p.goto(url + '#/' + routes[n - 1]);
  if (opts.demo) {
    await has('演示数据', p.locator('header'));
    return;
  }
  await p.getByLabel('10 位配对码').fill(pipe(name, 'open').code);
  await btn('打开工作台').click();
  await has('已连接', p.locator('header'));
  await p.getByTestId('source').waitFor();
  await has('UI' + String(n).padStart(2, '0') + ' ·');
}
async function start(prefix) {
  name = prefix + id();
  const state = pipe(name, 'start');
  url = state.url;
  active = true;
  assert(url.startsWith('http://127.0.0.1:'));
  log[name] = { instance: state.instance };
  await context();
}
async function context() {
  ctx = await browser.newContext({
    viewport: { width: 1440, height: 960 },
    serviceWorkers: 'block',
  });
  await ctx.addInitScript(() => {
    localStorage.setItem('activeModel', 'renamed-D1-r2-N1');
    localStorage.setItem('ML02', JSON.stringify({ accepted: true, count: 8, experience: true }));
  });
  await ctx.route('**/*', async (r) => {
    const req = r.request(),
      address = req.url();
    if (!address.startsWith(url)) {
      log.errors.push('outside');
      return r.abort();
    }
    if (demo && address.includes('/api/')) {
      log.errors.push('demo requested API');
      return r.abort();
    }
    if (offline && address.includes('/api/')) return r.abort();
    if (address.endsWith('/commands') || address.endsWith('/safety/yield')) {
      log.writes.push(req.postDataJSON().action || 'safety.yield');
    }
    if (address.endsWith('/bootstrap')) {
      const response = await r.fetch();
      last = await response.json();
      snapshots++;
      return r.fulfill({ response });
    }
    return r.continue();
  });
}
async function stop() {
  await ctx.close();
  if (active) {
    const result = pipe(name, 'exit');
    active = false;
    assert(result.verified);
    log[name].exit = result.cursor;
  }
}
async function all(mode) {
  const source = mode === 'local' ? '本机正式模式' : mode === 'fixture' ? '隔离测试' : '演示数据';
  const before = log.writes.length;
  for (let i = 1; i <= 19; i++) {
    await open(i, { demo: mode === 'demo' });
    let text = await p.locator('body').innerText();
    assert(text.includes(source), mode + ' ' + i);
    if (mode !== 'demo') {
      const x = last.verification.ML02;
      assert.equal(x.mode, mode);
      assert.equal(last.instanceId, log[name].instance);
      assert.equal(x.revision, mode === 'fixture' ? 2 : null);
      assert.equal(x.accepted, false);
      assert.equal(x.realPassed, null);
      assert(x.priorReview.completed && text.includes('D0、D1 无模型接入本人验收已完成'));
      const dossier = p.getByTestId('dossier');
      if (mode === 'local') {
        assert.equal(x.plan.revision, 1);
        assert.equal(x.plan.frozen, false);
        assert.equal(x.plan.executable, false);
        assert.equal(x.plan.passed, null);
        assert(text.includes('D2 草案 · 同源待证'));
        assert(last.capabilities.every((c) => c.ml02.planRevision === 1 && !c.ml02.actions.length));
        log.planDigest ??= x.plan.digest;
        assert.equal(x.plan.digest, log.planDigest);
        assert.equal('plannedPartitions' in x, i === 8);
        assert.equal(await dossier.count(), x.viewOnly ? 0 : 1);
        if (x.viewOnly) {
          assert(!x.dossier && !/UD-Q4|RadixArk|上游摘要/.test(JSON.stringify(last)));
          if (i === 8) assert(text.includes('拟分 4 区') && !x.manifest);
        } else {
          const view = await dossier.innerText();
          const proof = {
            1: '预案进度',
            9: '实验设计与来源',
            10: '预算与停止条件',
            11: '转换前提',
            12: '首答对照判据',
            13: '来源版本登记',
            14: '权限与工具环境',
            18: 'V0、V1 证据缺口',
            19: '预案交接',
          };
          assert(view.includes(proof[i]) && !(await dossier.locator('button,input,form').count()));
          assert(!x.dossier.origin.commonBackbone && !x.dossier.disk.schedulable);
          if (i === 9) {
            await dossier
              .locator('details')
              .evaluateAll((ds) => ds.forEach((e) => (e.open = true)));
            const detail = await dossier.innerText();
            assert(
              detail.includes('因果位移') &&
                detail.includes('先按场景族') &&
                detail.includes('00011-of-00011') &&
                detail.includes('00002-of-00002'),
            );
          }
          if (i === 14) assert(view.includes('Python 3.15.2'));
          if (i === 18) assert(view.includes('主干') && view.includes('未观测'));
        }
      } else {
        assert(!x.plan && !x.dossier && !text.includes('D2 草案'));
      }
      assert(last.verification.ML01.accepted);
      assert(text.includes('ML01 整体验收通过') && text.includes('ML02 未验证'));
      assert(
        text.includes(last.instanceId.slice(0, 10)) && text.includes(last.dataEpoch.slice(0, 10)),
      );
      assert(text.includes('v' + last.control.version));
      assert(!/演示场景|模拟量化|D04|CP-300/.test(text));
      if (mode === 'local') assert(!/虚构通过|D1-EX|原包已恢复/.test(text));
      if (mode === 'fixture') {
        assert(text.includes('D1-EX · r2'));
        assert(!text.includes('ML02 协议不兼容'), 'valid fixture must not show protocol error on UI' + i);
      }
      if ((i >= 2 && i <= 8) || (i >= 15 && i <= 17)) {
        assert(
          x.viewOnly &&
            !x.steps.length &&
            !x.actions.length &&
            !x.comparisons.length &&
            !x.artifacts.length,
        );
        assert(
          !/N1.compare|N0.build|O.restore|seed-r|N1净改善|inputDigest/.test(JSON.stringify(last)),
        );
        assert.equal('manifest' in x, i === 8);
        assert.equal(await tech().count(), 0);
        assert(!/N1.compare|N0.build|O.restore|seed-r|输入指纹|N1净改善/.test(text));
        if (i === 8) assert.equal(await p.getByTestId('meta').count(), 1);
        if (i >= 15) assert(text.includes('技术验证包无体验权限'));
        assert((await p.locator('main .panel button:disabled').count()) >= 1);
      } else assert.equal(await tech().count(), 1);
      if (i === 18) assert.equal(await p.locator('article[data-step]').count(), 8);
      if (i === 9) assert(await btn('开始训练').isDisabled());
      for (const width of [390, 1024, 1440]) {
        await p.setViewportSize({ width, height: 950 });
        const excess = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
        assert(excess <= 1, mode + ' ' + i + ' width ' + width + ' overflow ' + excess);
        if (width === 390 && mode === 'fixture' && [18, 19].includes(i)) await shot('mobile-' + i);
      }
      await shot(mode + '-' + i);
      log.routes.push({
        mode,
        id: i,
        route: routes[i - 1],
        instance: last.instanceId,
        epoch: last.dataEpoch,
        revision: x.revision,
        planDigest: x.plan?.digest,
        cursor: last.cursor,
        control: last.control.version,
        role: last.capabilities[i - 1].ml02.role,
        received: Object.keys(x),
        reason: last.capabilities[i - 1].reason,
        source: await p.getByTestId('source').innerText(),
        widths: [390, 1024, 1440],
      });
      if (mode === 'local') {
        offline = true;
        await btn('重新读取').click();
        await has('离线 · 最后观测');
        assert((await p.getByTestId('d2-state').innerText()).includes('同源待证'));
        assert((await p.locator('body').innerText()).includes('最近核验'));
        assert.equal(
          await p
            .locator('main .panel button:enabled:not(.link)')
            .filter({ hasNotText: '复制摘要' })
            .evaluateAll((bs) => bs.filter((b) => !b.closest('.queue')).length),
          0,
        );
        assert(!/原包已恢复|虚构通过|演示场景/.test(await p.locator('main').innerText()));
        if (i === 18) await shot('offline-18');
        log.routes.push({
          mode: 'offline',
          id: i,
          route: routes[i - 1],
          source: await p.getByTestId('source').innerText(),
          readOnly: true,
        });
      }
    } else {
      assert(
        text.includes('未连接真实服务') &&
          !text.includes('D1-EX') &&
          !text.includes('本机正式模式') &&
          !text.includes('D2 草案'),
      );
      if (i === 18) {
        await btn('修订演示输入').click();
        await shot('demo-18');
      }
      log.routes.push({
        mode,
        id: i,
        route: routes[i - 1],
        title: await p.locator('h1').innerText(),
      });
    }
    await p.close();
    offline = false;
  }
  assert.equal(before, log.writes.length);
  ok(
    'X01 X08 ' +
      mode +
      ' 19 routes, cache isolation and no writes' +
      (mode === 'local' ? ' + 19 offline' : ''),
  );
}
async function chain() {
  await open(18);
  await p.locator('[data-step="V3"] a').click();
  await has('构建与对照回执');
  assert(await btn('登记 N0 构建回执').isDisabled());
  await tech().getByText('管理时段').click();
  await p.getByRole('checkbox').check();
  await action('确认独占时段');
  await has('独占时段已确认');
  await route(11);
  await btn('登记 N0 构建回执').click();
  const first = p;
  await open(19);
  await action('接管训练控制', '本人接管');
  await has('本人 · 当前窗口');
  const other = p;
  p = first;
  await has('控制版本已变', p.locator('dialog'));
  await shot('stale-dialog');
  await btn('确认登记虚构回执', p.locator('dialog')).click();
  await has('控制版本已变');
  assert(await btn('登记 N0 构建回执').isDisabled());
  assert(!last.verification.ML02.task);
  p = other;
  await action('交还本地自主');
  await has('接管训练控制');
  await p.close();
  p = first;
  ok('X05 second window invalidated the original confirmation');
  await p.route(
    '**/api/v1/commands',
    async (r) => {
      const cmd = r.request().postDataJSON();
      assert.equal(cmd.action, 'd1.record');
      log.writes.push(cmd.action);
      const result = await r.fetch();
      assert.equal(result.status(), 200);
      log.receipt = await result.json();
      offline = true;
      await r.abort();
    },
    { times: 1 },
  );
  await action('登记 N0 构建回执', '登记虚构回执');
  await has('结果待核');
  await has('离线 · 最后观测');
  await shot('lost');
  const before = log.writes.length;
  offline = false;
  await btn('重新读取').click();
  await has('已连接', p.locator('header'));
  await has('已查到原操作');
  await has('构建完成', tech());
  await shot('v3-11');
  await tech().getByText('查看任务').click();
  await has(log.receipt.taskId, tech());
  await has('构建完成', tech());
  assert.equal(await tech().locator('canvas,progress').count(), 0);
  await shot('v3-10');
  await tech().getByText('版本回执').click();
  const n0 = p.locator('[data-package="N0"]');
  await has('待实推', n0);
  await has('未加载', n0);
  await has('构建完成', n0);
  await shot('v3-13');
  await tech().getByText('交接与让行').click();
  await has(log.receipt.taskId, tech());
  await btn('按原号查账').click();
  await has(log.receipt.operationId, p.getByTestId('found'));
  await has(log.receipt.taskId, p.getByTestId('found'));
  await shot('v3-19');
  await route(18);
  await has('等待证据', p.locator('[data-step="V3"]'));
  await p.locator('[data-step="V3"] summary').click();
  await has(log.receipt.taskId, tech());
  await shot('v3-18');
  await route(9);
  assert(await btn('开始训练').isDisabled());
  await shot('v3-9');
  assert.equal(log.writes.length, before);
  assert.equal(last.history.length, 1);
  ok('X03 X06 response discarded, reconnected, same receipt/task on 11/10/13/19/18, training off');
  await p.close();
  await open(19);
  await has(log.receipt.taskId, tech());
  await action('全部接管', '本人接管');
  await has('全部交还本地自主');
  await action('模拟协作恢复');
  await has('模拟恢复', tech());
  assert.equal(last.control.run, 'mine');
  assert.equal(last.control.review, 'mine');
  const summary = await p.locator('pre').innerText();
  assert(summary.includes(log.receipt.taskId) && summary.includes(log.receipt.operationId));
  assert(!/Bearer|code=|session|[A-Za-z]:\\|题文|答案|token/i.test(summary));
  await shot('takeover');
  await btn('立即让行', p.locator('header')).click();
  await has('立即让行 · 已成功');
  assert(last.policies.held && last.history.length === 1);
  await action('全部交还本地自主', '交还本地自主');
  await has('接管训练控制');
  assert.equal(last.control.run, 'local');
  ok(
    'X09 X10 re-pair, takeover, collaboration recovery, redacted handoff, yield and explicit return',
  );
  await btn('按原号查账').click();
  await has('当前修订 r1', p.getByTestId('found'));
  await route(18);
  await action('切换 r2 · 交付失败与原包回退', '切换测试修订');
  await has('D1-EX · r2');
  await route(19);
  assert.equal(await p.getByTestId('found').count(), 0);
  await p.getByLabel('原操作号').fill(log.receipt.operationId);
  await btn('按原号查账').click();
  await has('历史修订 r1', p.getByTestId('found'));
  await shot('history');
  await route(8);
  await has('D1-list-r2');
  await p.getByTestId('meta').getByText('查看验证中心').click();
  await has('虚构通过 6 / 8');
  ok('X04 X08 revision switch clears stale lookup, explicit history labeled, metadata round trip');
  await route(13);
  assert(await btn('登记 V7 回退回执').isDisabled());
  await route(14);
  await p.getByRole('checkbox').check();
  await action('确认独占时段');
  await has('独占时段已确认');
  await route(12);
  await action('登记 V6 失败回执', '登记虚构回执');
  await has('净变化 -1 题');
  await shot('v6-12');
  await route(18);
  await has('失败', p.locator('[data-step="V6"]'));
  await has('原包待恢复');
  await p.locator('[data-step="V7"] a').click();
  await action('登记 V7 回退回执', '登记虚构回执');
  await has('原包已恢复', tech());
  await route(1);
  await has('技术验证未通过', tech());
  await has('原包已恢复', tech());
  assert(last.history.length === 3);
  ok('X07 V6 failure and V7 success shown simultaneously');
  await p.close();
}
async function stream() {
  const before = log.writes.length;
  let injected = 0,
    seen = 0;
  await open(10, {
    setup: async (page) => {
      await page.route('**/api/v1/events?*', async (r) => {
        if (injected++) return r.fallback();
        seen = snapshots;
        const events = [
          { eventId: last.cursor - 1, entityRevision: last.revision - 1 },
          { eventId: last.cursor + 7, entityRevision: last.revision + 7 },
        ].map((e) => ({
          dataEpoch: last.dataEpoch,
          ...e,
          experiment: { revision: 1, state: '通过' },
        }));
        log.injected = events;
        await r.fulfill({
          status: 200,
          contentType: 'text/event-stream',
          body: events.map((e) => 'data: ' + JSON.stringify(e) + '\n\n').join(''),
        });
      });
    },
  });
  await has('事件流曾有缺口');
  await has('已连接', p.locator('header'));
  await has('原包已恢复', tech());
  assert(injected >= 1 && snapshots > seen);
  assert.equal(last.verification.ML02.revision, 2);
  assert.equal(last.history.length, 3);
  assert(!(await tech().innerText()).includes('N0.build'));
  await shot('event-gap');
  await p.close();
  await open(18, {
    setup: async (page) => {
      await page.route('**/api/v1/bootstrap', async (r) => {
        const res = await r.fetch(),
          json = await res.json();
        json.verification.ML02.contract = 99;
        return r.fulfill({ response: res, json });
      });
    },
  });
  await has('协议不兼容');
  assert.equal(await tech().count(), 0);
  assert(await btn('立即让行', p.locator('header')).isEnabled());
  await has('无模型小任务已验证');
  await shot('incompatible');
  await p.close();
  assert.equal(log.writes.length, before);
  ok(
    'X04 stale event, gap and closed stream resnapshot, incompatible contract leaves ML01 readable',
  );
}
async function main() {
  browser = await chromium.launch({
    channel: 'msedge',
    headless: true,
    args: ['--disable-gpu', '--disable-background-networking', '--no-first-run'],
  });
  log.edge = browser.version();
  await start('d1-');
  await chain();
  await stream();
  await all('fixture');
  await stop();
  await start('run-');
  await open(18, {
    setup: async (page) => {
      await page.route('**/api/v1/bootstrap', async (r) => {
        const res = await r.fetch(),
          json = await res.json();
        json.verification.ML02.plan.executable = true;
        return r.fulfill({ response: res, json });
      });
    },
  });
  await has('协议不兼容');
  assert.equal(await p.getByTestId('dossier').count(), 0);
  assert(await btn('立即让行', p.locator('header')).isEnabled());
  await p.close();
  ok('D2 inconsistent execution permission rejected without disabling ML01 yield');
  await all('local');
  const formal = pipe(name, 'status');
  await ctx.close();
  demo = await (await import('../dashboard/preview.mjs')).preview();
  url = demo.url;
  await context();
  await all('demo');
  const after = pipe(name, 'status');
  assert.equal(formal.cursor, after.cursor);
  log.formalCursor = [formal.cursor, after.cursor];
  await stop();
  assert.deepEqual(log.errors, []);
  assert.equal(log.routes.length, 76);
  log.success = true;
}
main()
  .catch(async (e) => {
    console.error(e.stack);
    log.failed = e.message;
    process.exitCode = 1;
    if (p && !p.isClosed()) {
      console.error(
        (
          await p
            .locator('main')
            .innerText()
            .catch(() => '')
        ).slice(0, 750),
      );
      if (!(await p.locator('input[type=password]').count())) await shot('failed');
    }
  })
  .finally(async () => {
    await browser?.close();
    if (active) pipe(name, 'exit');
    if (demo) demo.server.close();
    fs.writeFileSync(dest + '/ui.json', JSON.stringify(log, null, 2));
  });
