module.exports = async ({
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
}) => {
  const names = ['纯模型体验', '人格增强体验', '完整 Rel 体验'],
    routes = ['model', 'persona', 'rel'];
  const mode = (i, t = p) => t.locator('.mode button').nth(i);
  const allOff = async (t = p) => assert.equal(await t.locator('.mode button:disabled').count(), 3);
  await route('training');
  await snap('UI09');
  assert(await btn('演示启动预览').isDisabled());
  for (const s of ['断点不兼容', '断点缺失', '时段不足']) {
    await scene(s);
    await click('演示接管');
    await click('确认接管');
    assert(await btn('演示启动预览').isDisabled());
    await click('训练监控');
    assert(await btn('申请恢复').isDisabled());
    await click('训练控制台');
  }
  await scene('训练预检');
  await click('演示接管');
  await click('确认接管');
  await click('演示启动预览');
  await click('确认模拟启动');
  await p.waitForURL('**/#/monitor');
  await has('训练中');
  await click('重新量化');
  await click('查看历史失败 · v0.4');
  await has('输出分片');
  await snap('UI11');
  ok('C08 无效断点、版本、时段拦截，T04 启动与量化失败保护');
  await scene('全部可用');
  await click('模型实验室');
  await snap('UI12');
  assert(!(await p.locator('main').innerText()).includes('旧档案'));
  await click('查看显示稿');
  await p.getByText('选择方案乙').click();
  await click('锁定判断并揭示版本');
  await has('A / B');
  await snap('reveal');
  await click('版本管理');
  await snap('UI13');
  await p.locator('.entry').first().click();
  assert(await btn('查看回退影响').isDisabled());
  await p.locator('.entry').nth(1).click();
  await click('查看回退影响');
  await click('确认演示回退');
  await click('工作台');
  assert.equal(await p.getByLabel('当前模型').inputValue(), 'v0.2');
  ok('C09 锁定前不揭示、显示稿切换、失败候选禁用与回退');
  for (const [mask, s] of [
    '全部禁用',
    '仅纯模型',
    '仅人格增强',
    '前两项可用',
    '仅完整 Rel',
    '纯模型与 Rel',
    '人格与 Rel',
    '全部可用',
  ].entries()) {
    await scene(s);
    await snap('combo-' + mask);
    for (let i = 0; i < 3; i++) {
      const on = !!(mask & (1 << i));
      assert.equal(await mode(i).isEnabled(), on);
      assert.equal(await btn(names[i], p.locator('aside')).isEnabled(), on);
      if (on) {
        await mode(i).click();
        await p.waitForURL('**/#/experience/' + routes[i]);
        await click('结束体验');
        await p.waitForURL('**/#/home');
      } else {
        assert((await p.locator('.mode em').nth(i).innerText()).length >= 3);
      }
    }
  }
  for (const s of ['训练中', '等待时段', '模拟量化', '检查点未打包', '服务离线', '快照过期', '无权限']) {
    await scene(s);
    await allOff();
    await p.goto(url + '#/experience/rel');
    await p.waitForURL('**/#/home');
    assert.equal(await p.locator('.chat').count(), 0);
  }
  ok('C12 八种组合逐项核对侧栏与入口并实点全部允许路由，七种共同限制全锁');
  await scene('全部可用');
  const select = p.getByLabel('当前模型');
  await select.selectOption('v0.4');
  await allOff();
  await p.waitForTimeout(510);
  await allOff();
  await select.selectOption('v0.3');
  await allOff();
  await p.waitForTimeout(510);
  const other = await context.newPage();
  other.setDefaultTimeout(2500);
  await other.goto(url + '#/experience/persona');
  await other.waitForURL('**/#/home');
  for (let i = 0; i < 3; i++) {
    await mode(i).dblclick();
    await p.waitForURL('**/#/experience/' + routes[i]);
    assert(!(await txt()).includes('演练标志'));
    await other.getByText('另一窗口已在体验').first().waitFor();
    await allOff(other);
    await other.goto(url + '#/experience/model');
    await other.waitForURL('**/#/home');
    await p.getByLabel('演示消息').fill('演练标志' + i);
    await click('发送');
    await has('演练标志' + i);
    await snap('UI' + (15 + i));
    await click('工作台');
    assert.equal(await p.locator('.mode button:enabled').count(), 1);
    await mode(i).click();
    await has('演练标志' + i);
    await click(i === 2 ? '模拟状态过期' : '模拟权限撤回');
    await has('已停止新请求');
    assert(!(await txt()).includes('演练标志'));
    assert(await btn('发送').isDisabled());
    await click('结束体验');
    await p.waitForURL('**/#/home');
    await allOff();
    await scene('全部可用');
  }
  await other.close();
  ok('C13 双击、二窗口、直达、切版本、资料范围、上下文清空、撤权与过期');
};
