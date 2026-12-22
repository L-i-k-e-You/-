import { defineStore } from 'pinia';
import { useTrial } from './trial';
import { combos, ready, isExperience } from './pages';
const item = (title: string, source: string, question: string, options: string[]) => ({
  title,
  source,
  question,
  options,
  pick: '',
  reason: '',
  locked: false,
  independent: false,
  informed: false,
  rev: 1,
  base: 1,
  history: [] as string[],
  decision: '',
  comment: '',
});
export const useDesk = defineStore('desk', {
  state: () => ({
    version: 'v0.3',
    checking: false,
    controlVersion: 1,
    expected: 1,
    saveStatus: '未请求保存',
    savedStep: 0,
    expired: false,
    operation: '',
    opResult: '',
    opChoice: '仍未知',
    opKind: '',
    opSerial: 14,
    opActor: '',
    opVersion: 1,
    qualified: true,
    techList: false,
    lost: 0,
    session: 0,
    other: false,
    stopped: '',
    draft: '',
    messages: [] as { ask: string; reply: string }[],
    supports: !!navigator.locks,
    closing: false,
    starting: false,
    scene: '全部可用',
    phase: '无运行任务',
    released: [false, false, false],
    modal: '',
    note: '页面刷新将重置内存演示。',
    revision: 1,
    owner: '本地自主运行',
    scope: '全部接管',
    connected: false,
    book: true,
    font: 17,
    attempt: 1,
    eventTimes: ['19:42', '19:27', '18:55'],
    events: ['候选加载验证完成', '模型包校验完成', '演示资料 D03 已冻结'],
    queue: [
      item(
        '核对一句话的归属',
        '展厅记录 04 · 观察员写道，“她没有带走图纸。”记录员在旁注上写了“或许还想再核实一次”。',
        '谁提出了需要再次核实的猜测？',
        ['当事人', '记录员', '无法确定'],
      ),
      item(
        '确认知识来源的使用范围',
        '借阅单 08 · 材料仅限本次展览目录校对，复制栏未勾选。',
        '授权是否包含复制？',
        ['可以复制', '仅可校对', '无法确定'],
      ),
    ],
    chapter: 3,
    volume: 3,
    sourceId: 0,
    withdrawn: false,
    readIds: ['3.1', '3.2', '3.3', '3.5'],
    taskData: 'D03',
    dataset: 'D04',
    risk: '同源跨集',
    frozen: false,
    selected: 0,
    filter: '全部',
    request: 0,
  }),
  getters: {
    pendingOp(): boolean {
      return this.opResult === '结果待核';
    },
    opLabel(): string {
      return this.operation
        ? this.operation + ' · ' + this.opKind + ' · ' + this.opResult
        : '暂无待核操作';
    },
    fullStep(): number {
      return this.savedStep || (this.taskData === 'D04' ? 300 : 600);
    },
    nowStep(): number {
      return this.checkpoint === '无'
        ? 0
        : this.attempt > 1 ||
            this.savedStep ||
            this.phase.startsWith('已让行') ||
            this.phase.startsWith('已保存') ||
            this.phase === '本次已取消'
          ? this.fullStep
          : this.fullStep * 1.2;
    },
    position(): string {
      return (
        this.taskData +
        ' / ' +
        (this.checkpoint === '无'
          ? '无完整断点'
          : 'CP-' + this.fullStep + ' · 下一批 ' + (this.fullStep + 1))
      );
    },
    releaseText(): string {
      return this.stale
        ? '状态未知'
        : this.released.every(Boolean)
          ? '三项已确认'
          : this.occupied || this.pendingOp || this.phase === '量化中'
            ? '未确认全部释放'
            : '暂无释放记录';
    },
    heartbeat(): string {
      return this.stale ? '心跳未知或过期' : this.occupied ? '19:42 · 演示正常' : '无活动心跳';
    },
    actionGate(): string {
      return this.expected === this.controlVersion
        ? this.unavailable
        : '控制版本已变化，请关闭后重新核对';
    },
    canRecover(): boolean {
      return ['已暂停', '已让行，等待资源', '已保存并退出'].includes(this.phase);
    },
    isTechnical(): boolean {
      return ['N0', 'N1'].includes(this.version);
    },
    eligible(): boolean {
      return this.qualified && !this.current.informed;
    },
    disputed(): number {
      return this.queue.filter((q) => q.decision === '保留争议').length;
    },
    independentMissing(): number {
      return this.queue.filter((q) => !q.independent).length;
    },
    datasetGate(): string {
      return (
        this.unavailable || (this.withdrawn ? '来源已撤回' : this.risk === '检查通过' ? '' : this.risk)
      );
    },
    shared(): string {
      return this.isTechnical
        ? '仅限合成技术验证'
        : !this.supports
          ? '浏览器缺少会话互斥能力'
          : this.closing
            ? '正在核对释放'
            : this.other
              ? '另一窗口已在体验'
              : this.checking
                ? '新版本检查中'
                : this.unavailable ||
                  this.stopped ||
                  (this.version === 'v0.4'
                    ? '加载验证未通过'
                    : this.withdrawn && this.version === 'v0.3'
                      ? '来源已撤回'
                      : this.occupied
                        ? '占用或释放待核'
                        : this.limit ||
                          (this.phase === '无运行任务'
                            ? ''
                            : this.scene === '检查点未打包'
                              ? '仅有训练检查点'
                              : this.scene === '模拟量化'
                                ? '量化占用'
                                : '推理条件未核实'));
    },
    mask(): number {
      return this.version === 'v0.2'
        ? 1
        : this.scene === '部分可用'
          ? 1
          : Math.max(0, combos.indexOf(this.scene));
    },
    current: (s) => s.queue[s.selected],
    dirty: (s) => !!s.draft || s.queue.some((q) => !!((!q.locked && (q.pick || q.reason)) || q.comment)),
    pending: (s) => s.queue.filter((q) => !['本人确认', '修订后确认'].includes(q.decision)),
    occupied: (s) =>
      ['训练中', '暂停中', '已暂停', '正在让行', '释放待核', '请求未确认'].includes(s.phase),
    stale: (s) => ['心跳过期', '服务离线', '快照过期', '读取失败', '慢速读取'].includes(s.scene),
    unavailable(): string {
      return this.stale
        ? this.scene
        : this.scene === '权限过期'
          ? '操作权限已过期'
          : this.scene === '无权限'
            ? '当前操作未获授权'
            : '';
    },
    checkpoint: (s) =>
      [
        '等待独占时段',
        '待打包',
        '等待本人',
        '无运行任务',
        '等待预检',
        '量化中',
        '无任务',
        '提交结果待核',
        '打包完成待加载',
        '未上报',
      ].includes(s.phase)
        ? '无'
        : s.savedStep
          ? '第 ' + s.savedStep + ' 步 · CP-' + s.savedStep
          : s.taskData === 'D04'
            ? '第 300 步 · CP-300'
            : '第 600 步 · CP-600',
    limit(): string {
      return (
        this.unavailable ||
        (this.pendingOp ? '原操作结果待核，禁止重发' : this.expired ? '独占时段已到期' : '') ||
        (
          {
            等待时段: '资源安排未确认，保持等待',
            权限过期: '操作权限已过期，仅保留让行',
            零更新: '目标参数零更新，停止推进并核对梯度',
            非有限值: '梯度出现非有限值，隔离本次结果',
            时段不足: '剩余 1 分钟，退出需要 2 分钟',
            断点缺失: '优化器状态缺失',
            断点不兼容: 'D02 与 D03 版本不符',
            显存不足: '显存不足，需调整配置',
          } as Record<string, string>
        )[this.scene] ||
        ''
      );
    },
    canYield(): boolean {
      return (
        this.occupied &&
        (!this.unavailable || this.scene === '权限过期') &&
        ['训练中', '暂停中', '已暂停'].includes(this.phase)
      );
    },
    controller: (s) =>
      s.owner === '全部接管'
        ? '本人'
        : s.owner.startsWith('接管')
          ? '本人 · ' + s.owner.slice(2)
          : s.owner,
    status(): string {
      return this.stale ? '最后记录 · ' + this.phase : this.phase;
    },
    reviewGate(): string {
      return (
        this.unavailable ||
        (this.scene === '权限过期' ? '操作权限已过期' : '') ||
        (['全部接管', '接管审核'].includes(this.owner) ? '' : '请先接管审核')
      );
    },
    trainGate(): string {
      return (
        (this.session || this.other ? '体验会话尚未退出' : this.withdrawn ? '来源已撤回' : this.limit) ||
        (['全部接管', '接管训练'].includes(this.owner) ? '' : '请先接管训练')
      );
    },
  },
  actions: {
    block(id: number): string {
      if (!ready.includes(id)) return '待开发';
      if (!isExperience(id)) return '';
      if (this.session) return id === this.session ? '' : '请先结束当前体验';
      if (this.starting) return '正在核对会话';
      return (
        this.shared ||
        (this.mask & (1 << (id - 15))
          ? ''
          : [
              '最小身份配置未就绪',
              '人格档案待审核',
              this.version === 'v0.2' ? '接入版本不匹配' : '记忆访问未授权',
            ][id - 15])
      );
    },
    choose(version: string) {
      if (this.session || this.starting || this.closing) return;
      this.version = version;
      this.checking = true;
      const rev = this.revision;
      setTimeout(() => {
        if (this.revision === rev && this.version === version) this.checking = false;
      }, 450);
    },
    reset(scene: string) {
      if (this.session || this.starting || this.closing) return;
      const other = this.other;
      const seq = this.revision + 1;
      this.$reset();
      useTrial().$reset();
      this.revision = seq;
      this.scene = scene;
      this.other = other;
      this.phase =
        combos.includes(scene) || scene === '部分可用'
          ? '无运行任务'
          : (
              {
                训练预检: '等待预检',
                模拟量化: '量化中',
                时段不足: '已暂停',
                断点缺失: '已暂停',
                检查点未打包: '待打包',
                等待时段: '等待独占时段',
                断点不兼容: '已暂停',
                显存不足: '已失败',
                已完成待审: '已完成 · 待审核',
                无任务: '无任务',
                读取失败: '未上报',
                慢速读取: '未上报',
                审核冲突: '等待本人',
              } as Record<string, string>
            )[scene] || '训练中';
      if (scene.startsWith('D04')) {
        this.taskData = 'D04';
        this.frozen = true;
        this.owner = 'Codex 协作';
      }
      if (scene === '技术验证包') {
        this.version = 'N1';
        this.phase = '无运行任务';
      }
      if (scene === '仅本人意见') {
        this.qualified = false;
        this.phase = '等待本人';
        this.owner = '接管审核';
      }
      if (scene.endsWith('回执未知')) {
        this.phase = '提交结果待核';
        this.receipt(scene.slice(0, 2), '结果待核');
      }
      if (scene === '时段到期') {
        this.expired = true;
        this.yieldNow();
      }
      this.events[0] = this.phase;
      this.note = '已重置为「' + scene + '」，全部数据仅保留在内存。';
      if (scene === '审核冲突') {
        this.current.rev = 2;
        this.owner = '全部接管';
      }
      if (scene === '慢速读取')
        setTimeout(() => {
          if (this.revision === seq) {
            this.scene = '等待时段';
            this.phase = '等待独占时段';
            this.record('读取完成，等待确认时段');
          }
        }, 2500);
    },
    record(msg: string) {
      this.note = msg;
      this.events.unshift(msg);
      this.eventTimes.unshift('19:42');
    },
    swapCollaboration() {
      this.connected = !this.connected;
      this.record('协作状态已变化，控制人保持不变');
    },
    receipt(kind: string, result: string) {
      if (this.pendingOp) return;
      this.opActor = this.controller;
      this.opVersion = this.controlVersion;
      this.operation =
        (kind === '立即让行' ? 'Y' : kind === '打包' ? 'PK' : kind === '启动' ? 'ST' : 'OP') +
        '-' +
        String(this.opSerial++).padStart(3, '0');
      this.opKind = kind;
      this.opResult = result;
    },
    reconcile() {
      if (!this.pendingOp || this.stale) return;
      if (this.opChoice !== '仍未知') {
        this.opResult = this.opChoice;
        this.phase =
          this.opChoice === '失败' ? '无运行任务' : this.opKind === '启动' ? '训练中' : '打包完成待加载';
      }
      this.record('核对原回执 · ' + this.opLabel);
    },
    handBack() {
      if (!this.connected || this.actionGate || this.pendingOp) return;
      this.owner = 'Codex 协作';
      this.controlVersion++;
      this.record('显式交还协作');
      this.modal = '';
    },
    confirmAction() {
      if (this.actionGate || this.trainGate || !['训练中', '已暂停'].includes(this.phase)) return;
      const action = this.modal;
      if (!['暂停', '保存并退出', '取消尝试'].includes(action)) return;
      this.modal = '';
      if (action === '暂停') {
        this.pause();
        return;
      }
      if (action === '保存并退出') {
        if (this.scene === 'D04 保存失败') {
          this.receipt(action, '失败');
          this.saveStatus = '保存失败，保留 CP-300，仍占用资源';
          this.record(this.saveStatus);
          return;
        }
        this.savedStep = this.nowStep;
        this.saveStatus = '完整保存成功';
        this.phase = '已保存并退出';
      } else {
        this.lost = this.nowStep - this.fullStep;
        this.phase = '本次已取消';
      }
      this.receipt(action, '完成');
      this.released = [true, true, true];
      this.record(this.phase);
    },
    yieldNow() {
      if (!this.canYield) return;
      this.request++;
      this.receipt('立即让行', this.scene === '请求失联' ? '请求未确认' : '已受理');
      this.phase = this.scene === '请求失联' ? '请求未确认' : '正在让行';
      this.record(this.phase + ' · ' + this.operation);
      this.modal = '立即让行';
    },
    verify() {
      if (!['正在让行', '释放待核', '请求未确认'].includes(this.phase)) return;
      if (this.phase === '请求未确认') {
        this.record('未确认请求是否送达，禁止重发');
        return;
      }
      const gap = this.nowStep - this.fullStep;
      this.released = [this.scene !== '进程待核', this.scene !== '显存待核', this.scene !== '释放待核'];
      this.phase = this.released.every(Boolean) ? '已让行，等待资源' : '释放待核';
      if (this.released.every(Boolean)) {
        this.lost = gap;
        if (this.saveStatus.includes('失败'))
          this.saveStatus = '保存失败，保留 CP-' + this.fullStep + '，资源已释放';
      }
      this.opResult = this.phase;
      this.record(this.phase);
    },
    pause() {
      if (this.phase !== '训练中' || this.trainGate) return;
      this.receipt('保存并暂停', '已受理');
      this.phase = '暂停中';
      const key = this.revision;
      setTimeout(() => {
        if (key === this.revision && this.phase === '暂停中') {
          if (this.scene === 'D04 保存失败') {
            this.opResult = '失败';
            this.phase = '训练中';
            this.saveStatus = '保存失败，保留 CP-300，仍占用资源';
            this.record(this.saveStatus);
            return;
          }
          this.opResult = '完成';
          this.savedStep = this.nowStep;
          this.saveStatus = '完整保存成功';
          this.phase = '已暂停';
          this.record('已暂停，显存仍占用');
        }
      }, 450);
    },
    resume() {
      if (this.actionGate || this.trainGate || !this.canRecover || this.other || this.session) return;
      this.lost = 0;
      this.saveStatus = '上次完整点已载入';
      this.request = 0;
      this.receipt('恢复', '已受理');
      this.phase = '训练中';
      this.released = [false, false, false];
      this.attempt++;
      this.record('从' + this.checkpoint + '恢复');
      this.modal = '';
    },
    takeover() {
      if (this.actionGate || this.scene === '权限过期') return;
      this.controlVersion++;
      this.owner = this.scope;
      this.record('本人 · ' + this.scope + '，任务状态未改变');
      this.modal = '';
    },
    submit(personal = false) {
      const q = this.current;
      if (personal ? !!this.reviewGate : !this.eligible) return;
      if (this.unavailable || q.locked || !q.pick || !q.reason.trim()) return;
      if (q.base !== q.rev) {
        this.note = '该条目已被更新，草稿已保留';
        return;
      }
      q.locked = true;
      q.independent = !personal;
      q.history.push((personal ? '本人意见 · ' : '独立判断 · ') + q.pick + ' · ' + q.reason);
      this.record('判断已锁定 · ' + q.title);
    },
    decide(value: string) {
      const q = this.current;
      if (!q.locked || this.reviewGate || !q.comment.trim() || q.base !== q.rev) return;
      q.decision = value;
      q.history.push('本人 · r' + ++q.rev + ' · ' + value + ' · ' + q.comment);
      q.base = q.rev;
      q.comment = '';
      this.record(value + ' · ' + q.title);
    },
  },
});
