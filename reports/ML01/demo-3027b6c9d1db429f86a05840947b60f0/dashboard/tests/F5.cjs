module.exports = async (api) => {
  const { p, btn, click, has, txt, route, scene, snap, ok, assert } = api;
  const trial = (s) => p.getByLabel('验证场景').selectOption({ label: s });
  const select = (label, s) => p.getByLabel(label, { exact: true }).selectOption(s);
  const take = async () => {
    await click('演示接管');
    await click('确认接管');
  };
  const main = () => p.locator('main').innerText();
  await route('home');
  await scene('训练中');
  for (const [name, path] of [
    ['技术可行性验证中心', 'validation'],
    ['自主推进与交接中心', 'handoff'],
  ]) {
    await p.locator('.overview .line a[href="#/' + path + '"]').click();
    await p.waitForURL('**/#/' + path);
    await click('工作台');
    await btn(name).focus();
    await p.keyboard.press('Enter');
    await p.waitForURL('**/#/' + path);
    await click('工作台');
    await route(path);
    await has('训练中');
    assert.equal(await p.locator('.chat').count(), 0);
    await click('工作台');
  }
  for (const [i, s] of [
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
    for (let j = 0; j < 3; j++)
      assert.equal(await p.locator('.mode button').nth(j).isEnabled(), !!(i & (1 << j)));
  }
  ok('C15 工作台与侧栏键盘、直接地址、训练中非体验路由及 8 种模式');
  await route('validation');
  await has('尚未选择演示范围');
  await snap('initial');
  await trial('缺加载回执');
  await has('演示已通过 3/8');
  await snap('no-load');
  for (let i = 0; i < 8; i++) {
    const item = p.locator('.steps .entry').nth(i);
    await item.focus();
    await p.keyboard.press('Enter');
    assert.equal(await item.getAttribute('aria-current'), 'step');
    assert((await p.locator('.stepView a').count()) >= 2);
    if (i > 3) assert(await btn('演练当前步骤').isDisabled());
  }
  await click('定位当前步');
  await click('模拟补齐条件');
  for (let i = 3; i < 8; i++) await click('演练当前步骤');
  await has('演示已通过 8/8');
  await click('查看演示报告');
  await has('真实任务也保持禁用');
  await snap('report');
  await click('修订演示输入');
  await has('演示已通过 0/8');
  await has('已失效');
  await trial('学习无更新');
  await has('目标参数零更新');
  await p.getByRole('link', { name: /查看训练控制台/ }).click();
  await has('QSA LoRA');
  await p.locator('.trail a').first().click();
  await has('V4 / 失败');
  await p.waitForFunction(() => document.activeElement?.getAttribute('aria-current') === 'step');
  await trial('逐步演练');
  for (let i = 0; i < 8; i++) await click('演练当前步骤');
  await has('演示已通过 8/8');
  ok('C16 V0–V7 键盘、初始受阻、缺回执、补齐、学习失败、跳回、报告与修订失效');
  await route('training');
  await has('TC-40');
  assert.equal(await p.getByLabel('合成清单').locator('option').count(), 1);
  await p.locator('main summary').first().click();
  await has('alpha 16');
  await snap('technical-template');
  await click('人格训练');
  assert(!(await main()).includes('TC-40'));
  await scene('训练预检');
  await take();
  await select('恢复位置', '新任务 · 不沿用旧断点');
  await click('演示启动预览');
  await has('T04 / D03 / 新任务');
  await click('确认模拟启动');
  await has('任务状态 · D03');
  await has('D03 / CP-600');
  await scene('D04 协作离线');
  await route('training');
  assert.equal(await p.getByLabel('训练数据版本').inputValue(), 'D04');
  assert.equal(await p.getByLabel('恢复位置').inputValue(), '完整检查点 CP-300');
  await select('恢复位置', '完整检查点 CP-600');
  await has('跨版本断点不可用');
  ok('C17 合成模板及断点隔离、D03 新建、D04 预检与跨版阻断');
  await route('monitor');
  for (const [s, msg] of [
    ['零更新', '目标参数零更新'],
    ['非有限值', '梯度出现非有限值'],
    ['断点缺失', '优化器状态缺失'],
    ['心跳过期', '心跳未知或过期'],
  ]) {
    await scene(s);
    await has(msg);
  }
  for (const [action, confirm, result] of [
    ['保存并暂停', '确认演示暂停', '已暂停'],
    ['保存并退出', '确认保存并退出', '已保存并退出'],
    ['取消本次尝试', '确认取消尝试', '本次已取消'],
  ]) {
    await scene('D04 协作离线');
    await take();
    await click(action);
    await click(confirm);
    await has(result);
    if (action === '保存并退出') {
      await has('CP-360');
      await has('三项已确认');
      await route('training');
      assert.equal(await p.getByLabel('恢复位置').inputValue(), '完整检查点 CP-360');
      await route('monitor');
    }
  }
  await scene('D04 保存失败');
  await take();
  await has('未存 60 步');
  await click('保存并退出');
  await click('确认保存并退出');
  await has('保存失败，保留 CP-300');
  await snap('save-failed');
  await click('立即让行');
  await click('核对释放回执');
  await click('关闭');
  assert(!(await main()).includes('仍占用资源'));
  await click('申请恢复');
  await has('D04 / CP-300 · 下一批 301');
  assert(!(await p.locator('dialog').innerText()).includes('D03'));
  await snap('resume-300');
  await click('确认演示恢复');
  await has('T04 / 2');
  await has('300 / 1200');
  ok('C18 学习异常、心跳、缺优化器、暂停、退出、取消、保存失败→让行→D04 / CP-300 恢复');
  await scene('全部可用');
  await route('quantization');
  await has('复用 NVFP4 专家及尺度');
  await has('不适用');
  await click('完整 B');
  await has('独立专家校准');
  await route('validation');
  await trial('已学会，迁移未保留');
  await p.getByRole('link', { name: /查看模型实验室/ }).click();
  await has('交付端净减 1');
  await snap('transfer');
  await route('validation');
  await trial('无区分力');
  await route('lab');
  await has('无法归因');
  await route('validation');
  await trial('回退待核');
  await route('versions');
  await has('回退待核');
  assert.match(await main(), /同输入实推\s*待核/);
  await snap('rollback');
  await scene('技术验证包');
  assert(await btn('查看回退影响').isDisabled());
  await route('home');
  assert.equal(await p.locator('.mode button:disabled').count(), 3);
  ok('C19 两种 B、学习与交付分列、缺对照和回退实推、技术包禁用');
  await scene('D04 协作离线');
  await route('handoff');
  await snap('handoff');
  await click('本人接管');
  await click('模拟控制版本变化');
  assert(await btn('确认接管').isDisabled());
  await click('关闭');
  await click('本人接管');
  await p.getByText('接管训练', { exact: true }).click();
  await click('确认接管');
  for (const path of ['home', 'monitor', 'settings', 'handoff']) {
    await route(path);
    assert.match(await txt(), /本人 · 训练/);
    if (path === 'home') await p.locator('.overview summary').click();
    await has('CP-300');
    await has('T04 / 1');
  }
  await click('模拟协作恢复');
  await has('本人 · 训练');
  await click('预览脱敏交接摘要');
  assert.equal(await btn('确认交还协作').count(), 0);
  await click('查看交接差异');
  await snap('diff');
  await click('确认交还协作');
  await has('控制 v4 · Codex 协作');
  ok('C20 控制版本冲突、仅接管训练、四页同步、协作恢复不夺权、显式交还');
  for (const [s, key, path, decision, expected] of [
    ['启动回执未知', 'ST-014', 'training', '失败', '无运行任务'],
    ['打包回执未知', 'PK-014', 'quantization', '成功', '打包完成待加载'],
  ]) {
    await scene(s);
    await btn('查看原回执').dblclick();
    await has(key);
    await has('结果待核');
    await snap(key);
    await route(path);
    await has(key);
    assert(await btn(path === 'training' ? '演示启动预览' : '完整 B').isDisabled());
    await route('handoff');
    await select('模拟原回执', decision);
    await click('查看原回执');
    await has(expected);
    await has(key);
    assert(!(await main()).includes('015'));
  }
  await scene('权限过期');
  assert(await btn('保存并退出').isDisabled());
  assert(await btn('立即让行').isEnabled());
  await scene('时段到期');
  await click('核对释放回执');
  await click('关闭');
  await take();
  assert(await btn('申请恢复').isDisabled());
  await scene('显存待核');
  await click('立即让行');
  await click('核对释放回执');
  await has('缺少显存');
  await click('关闭');
  assert.equal(await btn('申请恢复').count(), 0);
  ok('C21 启动及打包未知原号对账、双击、失败与成功、到期让行、释放不全不可恢复');
  await scene('仅本人意见');
  await route('reading');
  await click('续接下一段');
  await click('模拟补读当前片段');
  await has('两段已遍历');
  await click('查看对应提取');
  await has('不能归为修复员本人的动机');
  await has('假设不算经历');
  await route('profile');
  await has('例外 r2');
  await route('evidence');
  await has('旁人推测');
  await route('review');
  await p.getByText('记录员', { exact: true }).click();
  await p.locator('textarea').fill('仅虚构意见');
  assert(await btn('提交独立判断').isDisabled());
  await click('记录本人意见');
  await has('仍缺独立判断');
  await p.getByLabel('裁决理由').fill('待核对');
  await click('保存本人裁决');
  await snap('ineligible');
  await route('samples');
  await p.locator('summary').first().click();
  await has('变体甲');
  await route('datasets');
  await has('争议 1 组');
  await click('合成技术验证');
  assert.equal(await btn('冻结版本预览').count(), 0);
  await click('人格训练');
  await select('隔离演练', '检查通过');
  await has('仅纳入已审核 G04');
  await snap('isolate');
  await click('冻结版本预览');
  await click('确认模拟冻结');
  await route('evidence');
  await click('预览来源撤回');
  await click('确认演示撤回');
  await route('training');
  await has('来源已失效');
  assert(await btn('演示启动预览').isDisabled());
  await scene('全部可用');
  ok('C22 续接、推测、例外、独立资格拦截、争议隔离、仅冻结 G04、撤回传递');
};
