module.exports = async (api) => {
  const { p, context, btn, click, has, txt, route, scene, snap, size, fits, ok, url, assert } = api;
  await require('./F2.cjs')(api);
  await require('./F3.cjs')(api);
  const paths =
    'home reading extraction profile evidence review samples datasets training monitor quantization lab versions settings validation handoff'.split(
      ' ',
    );
  await route('home');
  for (const s of ['进程待核', '显存待核']) {
    await scene(s);
    await click('演示让行');
    await click('核对释放回执');
    await has('停止重试');
    await click('关闭');
  }
  for (const s of ['无任务', '无权限', '已完成待审', '显存不足', '慢速读取', '服务离线', '读取失败']) {
    await scene(s);
    await fits();
    if (s === '读取失败') {
      await click('重新读取');
      await has('资源安排未确认');
    }
  }
  await scene('训练预检');
  await click('演示接管');
  await click('确认接管');
  await p.locator('.queue>button').first().click();
  await p.getByText('记录员', { exact: true }).click();
  await p.locator('textarea').fill('虚构材料中的署名与时间需要分别核对。'.repeat(40));
  await click('提交独立判断');
  await p.getByLabel('裁决方式').selectOption('本人确认');
  await p.getByLabel('裁决理由').fill('演示复核完成');
  await click('保存本人裁决');
  await click('数据版本');
  await p.getByLabel('隔离演练').selectOption('检查通过');
  await click('冻结版本预览');
  await click('确认模拟冻结');
  await click('训练控制台');
  await p.getByLabel('训练数据版本').selectOption('D04');
  await p.getByLabel('恢复位置').selectOption('完整检查点 CP-600');
  await has('跨版本断点不可用');
  assert(await btn('演示启动预览').isDisabled());
  await p.getByLabel('恢复位置').selectOption('新任务 · 不沿用旧断点');
  await click('演示启动预览');
  await click('确认模拟启动');
  await p.waitForURL('**/#/monitor');
  await has('任务状态 · D04');
  await snap('frozen-monitor');
  await click('立即让行');
  await click('核对释放回执');
  await click('关闭');
  await click('版本管理');
  await click('查看回退影响');
  await click('确认演示回退');
  await click('系统设置');
  await click('预览脱敏交接摘要');
  await has('r2');
  await snap('journey');
  await click('关闭');
  ok('C11 同一内存状态接管、审核、D04 冻结、D03 断点不兼容拦截、D04 新任务监控、让行、回退、摘要');
  await scene('全部可用');
  for (const [w, h] of [
    [1440, 900],
    [1366, 768],
    [1024, 768],
    [720, 450],
    [390, 844],
  ]) {
    await size(w, h);
    await scene('全部可用');
    for (const [i, path] of paths.entries()) {
      await route(path);
      if (path === 'validation') {
        await scene('无任务');
        await p.getByLabel('验证场景').selectOption('已学会，迁移未保留');
      }
      if (path === 'handoff') await scene('D04 协作离线');
      if (path === 'monitor') {
        await scene('事件缺口');
      }
      if (path === 'quantization') await scene('全部可用');
      await p.waitForTimeout(75);
      await fits();
      if (path === 'validation' && w === 390)
        assert(
          await p.locator('.stepView .scroll').evaluate((el) => el.scrollWidth <= el.clientWidth + 1),
        );
      assert((await txt()).includes('未连接真实服务'));
      assert.equal(
        await p.locator('h1').innerText(),
        [
          '工作台',
          '原作阅读',
          '人格提取',
          '人格档案',
          '证据管理',
          '审核中心',
          '数据制作',
          '数据版本',
          '训练控制台',
          '训练监控',
          '重新量化',
          '模型实验室',
          '版本管理',
          '系统设置',
          '技术可行性验证中心',
          '自主推进与交接中心',
        ][i],
      );
      assert(!(await txt()).includes('页面异常'));
      if (w === 1440 || w === 390)
        await snap('v' + w + '-UI' + String(i >= 14 ? i + 4 : i + 1).padStart(2, '0'));
    }
    await route('home');
    await scene('全部可用');
    for (let i = 0; i < 3; i++) {
      const el = p.locator('.mode button').nth(i);
      await el.focus();
      await p.keyboard.press('Enter');
      await p.waitForURL('**/#/experience/*');
      await p.getByLabel('演示消息').fill('仅作键盘演示');
      await p.keyboard.press('Enter');
      await has('仅作键盘演示');
      await fits();
      if (w === 1440 || w === 390) await snap('v' + w + '-UI' + (i + 15));
      if (w === 390) {
        await click('模拟状态过期');
        assert(await btn('发送').isDisabled());
      }
      await btn('结束体验').focus();
      await p.keyboard.press('Enter');
      await p.waitForURL('**/#/home');
      if (w === 390) await scene('全部可用');
    }
    ok(w + '×' + h + ' 全 19 页布局、三体验键盘进出');
  }
  await click('打开导航');
  await p.keyboard.press('Escape');
  await p.waitForTimeout(70);
  assert(await btn('打开导航').evaluate((el) => el === document.activeElement));
  await p.locator('.mode button').first().click();
  await p.waitForURL('**/#/experience/model');
  await p.reload();
  await p.waitForURL('**/#/home');
  assert.equal(await p.locator('.chat').count(), 0);
  ok('C14 窄窗、过期、刷新回安全初态、会话独立');
  await route('reading');
  await click('深色');
  await p.getByLabel(/字号/).focus();
  await p.keyboard.press('End');
  await has('字号 22');
  await fits();
  await snap('dark-reading');
  await route('review');
  await p.locator('textarea').fill('长中文演示文本'.repeat(64));
  await click('重置演示');
  await click('取消');
  assert((await p.locator('textarea').inputValue()).length > 400);
  await click('重置演示');
  await click('放弃草稿并重置');
  ok('C10 主题与字号、长中文、空态、慢速、读取失败重试、无权限、陈旧、草稿取消');
};
