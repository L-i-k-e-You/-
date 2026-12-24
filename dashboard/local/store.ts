import { defineStore } from 'pinia';
import { computed, ref, shallowRef } from 'vue';
import { parser, classify } from './events';
import { compatible, type Tech } from './technical';
export const build = 'ML01-1.0.2';
const base = '/api/v1/';
export const names: Record<string, string> = {
  'd1.init': '初始化隔离替身',
  'd1.record': '登记虚构回执',
  'd1.select': '切换测试修订',
  'd1.reconnect': '模拟协作恢复',
  'd1.receipt': '测试回执入账',
  'window.set': '确认独占时段',
  'window.revoke': '撤回本次许可',
  'dispatch.hold': '停止派发',
  'control.takeover': '本人接管',
  'control.handover': '交还本地自主',
  'selfcheck.start': '开始自检',
  'task.pause': '暂停',
  'task.continue': '继续',
  'task.save_exit': '保存并退出',
  'safety.yield': '立即让行',
  'task.resume': '从完整断点继续',
  'task.cancel': '取消任务',
  starting: '启动中',
  running: '运行中',
  paused: '已暂停',
  pausing: '暂停中',
  continuing: '继续中',
  saving: '保存退出中',
  cancelling: '取消中',
  cancelled: '已取消',
  stopped: '已停可恢复',
  completed: '已完成',
  failed: '失败',
  invalid: '已失效',
  reserved: '已保留',
  free: '未占用',
  busy: '占用中',
  releasing: '释放中',
  released: '已释放',
  pending: '待核',
  mine: '本人 · 当前窗口',
  other: '本人 · 其他窗口',
  local: '本地自主',
  accepted: '已受理',
  succeeded: '已成功',
  startup: '服务启动',
  progress: '处理编号',
  receipt: '操作回执',
  committed: '登记完整点',
  checkpoint: '保存清单',
  heartbeat: '执行器心跳',
  release: '核对释放',
  reconciled: '补记完整点',
  fallback: '回退完整点',
  quarantine: '隔离残片',
  stopping: '停止派发',
  revoked: '撤回许可',
  restored: '备份还原',
  run: '运行控制',
  review: '审核控制',
  all: '全部范围',
};
export const label = (v: string) => names[v] || v;
export const short = (v?: string) => v?.slice(0, 10) || '—';
export const clock = (v?: number) =>
  v ? new Date(v * 1000).toLocaleTimeString('zh-CN', { hour12: false }) : '—';
type Task = {
  kind: string;
  unitId?: string;
  revision?: number;
  taskId: string;
  attemptId: number;
  observedStep: number;
  durableStep: number;
  heartbeatAt: number;
  phase: string;
  reasonCode: string;
  checkpointRef: string;
  taskRevision: number;
};
type Receipt = {
  experiment?: { revision: number; unitId: string };
  operationId: string;
  status: string;
  action: string;
  updatedAt: number;
  reasonCode: string;
  attemptId: number;
  taskId: string;
};
type Snap = {
  apiVersion: number;
  instanceId: string;
  frontBuild: string;
  source: string;
  dataEpoch: string;
  revision: number;
  cursor: number;
  observedAt: number;
  validUntil: number;
  task?: Task;
  history: Task[];
  inputVersion: string;
  schema: number;
  buildId: string;
  capabilities: { page: number; reason: string; nextPage: number; access: string; feature: string }[];
  errors: Record<string, string>;
  permissions: Record<string, string | null>;
  policies: {
    held: boolean;
    restored: boolean;
    revision: number;
    reason: string;
    window?: { start: number; end: number; margin: number };
  };
  control: {
    version: number;
    run: string;
    review: string;
    changes: { scope: string; version: number; at: number; action: string; cursor: number }[];
  };
  resources: {
    slot: string;
    release?: { process: boolean; locks: boolean; checkedAt: number; releaseId: string };
  };
  attempts: {
    attemptId: number;
    phase: string;
    step: number;
    startStep: number;
    durableStep: number;
    reasonCode: string;
    at: number;
    endedAt: number;
  }[];
  events: {
    eventId: number;
    kind: string;
    at: number;
    step: number;
    attemptId: number;
    reasonCode: string;
  }[];
  checkpoints: {
    id: string;
    step: number;
    nextStep: number;
    total: number;
    valid: boolean;
    attemptId: number;
    at: number;
  }[];
  operations: Receipt[];
  verification: {
    ML01: { status: string; gpu: string; owner: string; evidence: string; scope?: string };
    ML02: Tech;
  };
};
type Command = {
  operationId: string;
  intentId: string;
  action: string;
  params: Record<string, unknown>;
  expectedControlVersion: number;
  expectedRevision: number;
  expectedInstance: string;
  policy: number;
  generation: number;
  targetRef: string;
  fixtureVersion?: number;
};
const sleep = (n: number) => new Promise((r) => setTimeout(r, n));
class ApiError extends Error {
  constructor(
    public code: string,
    detail: string,
  ) {
    super(detail);
  }
}
export const useControl = defineStore('local', () => {
  const displayEpoch = ref(Math.floor(Date.now() / 1000));
  const snapshot = shallowRef<Snap>(),
    online = ref(false),
    paired = ref(false),
    note = ref(''),
    busy = ref(false),
    intent = ref<Command>(),
    unknown = ref(''),
    gap = ref(false),
    recent = ref(''),
    yielding = ref(false);
  const tech = computed(() => {
    const s = snapshot.value;
    const x = s && compatible(s.verification.ML02, s.control.version, s.policies.revision);
    return x && x.mode === pairedMode.value ? x : undefined;
  });
  const pairedMode = ref<string>();
  const found = shallowRef<Receipt>();
  let pageId = 1;
  function pageGroup(id: number) {
    return id === 8 ? 'metadata' : (id >= 2 && id <= 7) || (id >= 15 && id <= 17) ? 'isolated' : 'full';
  }
  function setPage(id: number) {
    if (!Number.isInteger(id) || id < 1 || id > 19) return;
    const changed = pageGroup(pageId) !== pageGroup(id);
    pageId = id;
    if (changed && key) void refresh();
  }
  let key = '',
    seq = 0,
    abort: AbortController | undefined,
    verified = 0,
    pulse = 0;
  const writable = computed(() => online.value && !busy.value && !unknown.value && !intent.value);
  function reason(action: string) {
    if (!online.value) return '连接待核';
    if (unknown.value) return '请先查原操作';
    const why = snapshot.value?.permissions[action];
    return why ? snapshot.value?.errors[why] || why : '';
  }
  function clear() {
    key = '';
    seq++;
    abort?.abort();
    paired.value = online.value = false;
    snapshot.value = undefined;
    found.value = undefined;
    pairedMode.value = undefined;
    intent.value = undefined;
    unknown.value = '';
    recent.value = '';
    gap.value = false;
  }
  function headers() {
    return {
      'X-ML01-Build': build,
      'X-ML02-Page': String(pageId),
      'X-ML02-Events': 'cursor',
      Authorization: 'Bearer ' + key,
      'Content-Type': 'application/json',
    };
  }
  async function call(path: string, body?: unknown) {
    const gen = seq;
    const r = await fetch(base + path, {
      method: body ? 'POST' : 'GET',
      headers: headers(),
      body: body ? JSON.stringify(body) : undefined,
      cache: 'no-store',
      redirect: 'error',
      credentials: 'omit',
      signal: AbortSignal.timeout(5000),
    });
    const data = await r.json();
    if (gen !== seq) throw Error('会话已切换');
    if (!r.ok) {
      if (r.status === 401 || data.code === 'VERSION') {
        clear();
        note.value = data.detail;
      }
      throw new ApiError(data.code, data.detail || '状态未确认');
    }
    return data;
  }
  async function refresh() {
    if (!key) return false;
    const gen = seq;
    const group = pageGroup(pageId);
    try {
      const next: Snap = await call('bootstrap');
      if (gen !== seq) return false;
      if (group !== pageGroup(pageId)) return !!snapshot.value;
      const old = snapshot.value;
      if (
        next.source !== 'local' ||
        next.apiVersion !== 1 ||
        next.frontBuild !== build ||
        (old && (old.instanceId !== next.instanceId || old.dataEpoch !== next.dataEpoch))
      ) {
        clear();
        note.value = '实例或版本改变，请重新配对。';
        return false;
      }
      if (
        old &&
        (old.cursor > next.cursor || old.revision > next.revision || old.observedAt > next.observedAt)
      )
        return true;
      if (Date.now() / 1000 >= next.validUntil) throw Error();
      if (old?.verification.ML02?.revision !== next.verification.ML02?.revision) {
        found.value = undefined;
        recent.value = '';
      }
      snapshot.value = next;
      verified = Date.now();
      online.value = true;
      if (unknown.value && next.operations.some((o) => o.operationId === unknown.value)) {
        note.value = '已查到原操作，结果见回执。';
        recent.value = unknown.value;
        unknown.value = '';
      }
      return true;
    } catch {
      if (gen === seq) online.value = false;
      return false;
    }
  }
  async function watch(gen: number) {
    let backoff = 400;
    while (gen === seq && key) {
      try {
        if (!(await refresh()) || gen !== seq) throw Error();
        const ctl = (abort = new AbortController());
        pulse = Date.now();
        const res = await fetch(base + 'events?after=' + snapshot.value!.cursor, {
          headers: headers(),
          signal: ctl.signal,
          credentials: 'omit',
          redirect: 'error',
        });
        if (!res.ok || !res.body) throw Error();
        const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
        let update = false;
        let seen = {
          dataEpoch: snapshot.value!.dataEpoch,
          cursor: snapshot.value!.cursor,
          revision: snapshot.value!.revision,
        };
        const consume = parser((data) => {
          const event = JSON.parse(data);
          const change = classify(seen.cursor > snapshot.value!.cursor ? seen : snapshot.value!, event);
          if (change === 'old') return;
          if (change !== 'refresh') {
            gap.value = true;
            online.value = false;
          }
          seen = { dataEpoch: event.dataEpoch, cursor: event.eventId, revision: event.entityRevision };
          update = true;
        });
        while (gen === seq) {
          const { done, value } = await reader.read();
          if (done || gen !== seq) throw Error();
          pulse = Date.now();
          backoff = 400;
          consume(value);
          if (update || pulse - verified >= 2800) {
            update = false;
            if (!(await refresh())) throw Error();
          }
        }
      } catch {
        if (gen !== seq) return;
        abort?.abort();
        online.value = false;
        await sleep(backoff);
        backoff = Math.min(4000, backoff * 2);
      }
    }
  }
  setInterval(() => {
    displayEpoch.value = Math.floor(Date.now() / 1000);
    if (key && (Date.now() - verified > 5600 || Date.now() - pulse > 5500)) {
      online.value = false;
      abort?.abort();
    }
  }, 500);
  window.addEventListener('focus', () => {
    if (key) {
      online.value = false;
      void refresh();
    }
  });
  async function pair(code: string) {
    busy.value = true;
    try {
      const result = await call('session/pair', { code });
      key = result.token;
      pairedMode.value = result.ml02Mode;
      paired.value = true;
      note.value = '';
      void watch(++seq);
    } catch (e) {
      note.value = e instanceof ApiError ? e.message : '服务离线，请用启动器查看状态。';
    } finally {
      busy.value = false;
    }
  }
  async function logout() {
    try {
      await call('session/close', {});
    } catch {
    } finally {
      clear();
      note.value = '已清除此页的授权。任务仍受原时段约束。';
    }
  }
  async function prepare(action: string, params: Record<string, unknown> = {}) {
    // The generic permission describes the run scope. The preflight checks the requested scope.
    if (!writable.value || (action !== 'control.handover' && reason(action))) return;
    busy.value = true;
    try {
      if (!(await refresh())) throw Error('连接待核');
      if (
        action.startsWith('d1.') &&
        !tech.value?.actions.some(
          (a) => a.action === action && !a.reason && JSON.stringify(a.params) === JSON.stringify(params),
        )
      ) {
        d1Changed();
        return;
      }
      intent.value = await call('preflights', { action, params });
    } catch (e) {
      note.value = e instanceof ApiError ? e.message : '预检失败，请重新读取。';
    } finally {
      busy.value = false;
    }
  }
  function d1Changed() {
    note.value = '技术协议、修订或许可已变，请核对当前状态再预检。';
  }
  async function send(emergency = false) {
    const cmd = intent.value;
    if (emergency ? yielding.value : !cmd || busy.value || !online.value) return;
    const oid = emergency ? crypto.randomUUID().replaceAll('-', '') : cmd!.operationId;
    if (emergency) yielding.value = true;
    else busy.value = true;
    intent.value = undefined;
    try {
      if (!emergency && !(await refresh())) throw Error();
      if (!emergency && cmd?.action.startsWith('d1.') && tech.value?.mode !== 'fixture') {
        d1Changed();
        return;
      }
      const op: Receipt = await call(
        emergency ? 'safety/yield' : 'commands',
        emergency ? { operationId: oid } : cmd,
      );
      recent.value = op.operationId;
      note.value = label(op.action) + ' · ' + label(op.status) + ' · ' + short(op.operationId);
    } catch (e) {
      if (e instanceof ApiError && e.code !== 'STORAGE_UNSAFE') note.value = e.message;
      else if (key) {
        unknown.value = oid;
        note.value = '结果待核，请查原操作。不要重复开始。';
      }
    } finally {
      await refresh();
      if (emergency) yielding.value = false;
      else busy.value = false;
    }
  }
  async function lookup(id: string = unknown.value) {
    found.value = undefined;
    const revision = tech.value?.revision;
    if (!/^[a-f0-9]{32}$/.test(id)) {
      note.value = '请提供完整的 32 位操作号。';
      return;
    }
    try {
      const op = await call('operations/' + id);
      if (revision !== tech.value?.revision) return;
      if (op.operationId !== id) throw Error();
      found.value = op;
      if (unknown.value === id) unknown.value = '';
      note.value = label(op.action) + ' · ' + label(op.status);
    } catch {
      note.value = '未确认原操作。先立即让行，核对回执后重新配对。';
    }
  }
  return {
    displayEpoch,
    snapshot,
    tech,
    found,
    pairedMode,
    setPage,
    online,
    paired,
    busy,
    writable,
    note,
    intent,
    unknown,
    gap,
    recent,
    yielding,
    reason,
    refresh,
    pair,
    logout,
    prepare,
    send,
    lookup,
  };
});
