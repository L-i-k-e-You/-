import { defineStore } from 'pinia';
export const tests = [
  {
    title: '范围与判据',
    ask: '本次允许验证哪些内容？',
    needs: '合成清单 S01 · 独占时段 · 固定留出 12 对及回归判据',
    proof: '仅合成技术任务，19:00–20:30，净增正确且无关键退化。',
    missing: '尚未选择演示范围，真实许可与时段均未核实',
    pages: [14, 9],
  },
  {
    title: '同源与输入',
    ask: '输入和目标是否一致？',
    needs: '同源训练与合并修订 · 词表 · 前缀 · 回复掩码 · 资源预算',
    proof: '演示修订一致，词表 W1，输入 384 / 512 token，回复目标 96，掩码与前缀一致。',
    missing: '生成前缀与输入修订尚未匹配',
    pages: [9],
  },
  {
    title: '权重映射',
    ask: '投影位置与变化是否保留？',
    needs: 'QSA 十层 Q/K/V/O · 门控 · 零增量与已知坐标',
    proof: '40 个投影均定位，门控冻结，零增量一致，已知坐标与行尺度编码变化可见。',
    missing: '编码后坐标变化消失',
    pages: [11],
  },
  {
    title: '无增量包',
    ask: '基线包可以加载并完成同输入推理吗？',
    needs: '只读原包 O 与同源 N0 分别登记 · 构建 · 加载 · 实推',
    proof: 'O-01 与 N0-01 均有独立加载和同输入实推回执，N0 无增量。',
    missing: 'N0 已打包，缺少加载与同输入实推回执',
    pages: [11, 13],
  },
  {
    title: '学习对照',
    ask: '损失下降伴随有效学习吗？',
    needs: 'G0 关闭与 G1 开启 · 有效梯度 · 目标更新 · 冻结项与退化',
    proof: '虚构梯度有限，目标更新，非目标冻结，固定配对有净收益。',
    missing: '损失下降但目标参数零更新，无法证明学习',
    pages: [9, 10, 12],
  },
  {
    title: '存档与恢复',
    ask: '完整断点能从下一批继续吗？',
    needs: '适配器冷载与完整断点分查 · 步号 · 优化器 · 调度器 · 随机状态 · 释放',
    proof: 'S01 冷载一致，技术断点 TC-40，下一批 41，状态、顺序和释放回执齐全。',
    missing: '只有适配器，缺优化器与下一批位置',
    pages: [10],
  },
  {
    title: '增量迁移',
    ask: '训练侧的改善保留到交付包了吗？',
    needs: 'N0 与 N1 同源 · 仅增量差异 · 有效变化 · 加载实推 · 退化',
    proof: 'N1-01 目标投影有变化，保留配对收益，加载与实推回执齐全。',
    missing: '训练侧有效，交付包未保留改善',
    pages: [11, 12],
  },
  {
    title: '原包回退',
    ask: '原包真的恢复了吗？',
    needs: '原包 O 指纹 · 独立环境重载 · 同输入实推 · 资源释放',
    proof: 'O-01 指纹一致，重载与同输入实推成功，三项资源释放已核对。',
    missing: '原包已重载，缺少同输入实推回执',
    pages: [13],
  },
];
export const trialScenes = [
  '初始受阻',
  '逐步演练',
  '缺加载回执',
  '学习无更新',
  '已学会，迁移未保留',
  '无区分力',
  '回退待核',
];
const positions = [0, 0, 3, 4, 6, 4, 7];
export const useTrial = defineStore('trial', {
  state: () => ({
    scenario: trialScenes[0],
    rev: 1,
    index: 0,
    count: 0,
    fault: 0,
    bRoute: '简化 B',
    history: [] as string[],
    report: false,
    technical: false,
    showPair: false,
  }),
  getters: {
    current: (s) => tests[s.index],
    reason(s): string {
      return s.fault < 0
        ? ''
        : s.scenario === '无区分力'
          ? '两组处理相同，缺有效对照，无法归因'
          : tests[s.fault].missing;
    },
    summary(): string {
      return this.count === 8
        ? '八步演示完成，真实能力仍未验证'
        : 'V' + this.count + ' · ' + (this.reason || tests[this.count].title + '待演练');
    },
    stateAt: (s) => (i: number) =>
      i < s.count
        ? '演示通过'
        : i === s.fault
          ? i === 0
            ? '受阻'
            : [3, 7].includes(i)
              ? '待核'
              : s.scenario === '无区分力'
                ? '待核'
                : '失败'
          : '未开始',
    rollback: (s) =>
      ['原包 O 指纹', '独立环境重载', '同输入实推', '资源释放'].map((label, i) => ({
        label,
        status: s.count === 8 || (s.fault === 7 && i !== 2) ? '演示已核' : '待核',
      })),
    pairs(s) {
      const missing = [0, 0, 0, 12],
        flat = s.scenario === '无区分力';
      return [
        {
          name: 'G0 / G1',
          use: '训练端学习',
          values: s.count >= 5 ? [5, 1, 6, 0] : s.fault === 4 && !flat ? [1, 1, 10, 0] : missing,
        },
        {
          name: 'N0 / N1',
          use: '交付端迁移',
          values: s.count >= 7 ? [4, 1, 7, 0] : s.fault === 6 ? [1, 2, 9, 0] : missing,
        },
        { name: 'O / N0', use: '来源与构建', values: s.count >= 4 ? [1, 1, 10, 0] : missing },
      ];
    },
  },
  actions: {
    select(scene: string) {
      const i = trialScenes.indexOf(scene);
      if (i < 0) return;
      this.scenario = scene;
      this.count = this.index = positions[i];
      this.fault = i === 1 ? -1 : this.index;
      this.report = false;
    },
    advance() {
      if (this.index !== this.count || this.fault >= 0 || this.count === 8) return;
      this.count++;
      this.index = Math.min(7, this.count);
    },
    repair() {
      if (this.index !== this.fault || this.fault === 0) return;
      this.history.unshift(
        'r' + this.rev + ' · V' + this.index + ' · ' + this.reason + '。已保留原结果，等待新证据。',
      );
      this.fault = -1;
      this.scenario = '逐步演练';
    },
    revise() {
      this.history.unshift(
        'S01 / r' + this.rev + ' · ' + this.count + '/8 · ' + this.summary + ' · 已失效',
      );
      this.rev++;
      this.select('逐步演练');
    },
  },
});
