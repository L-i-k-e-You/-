<script setup lang="ts">
import { computed, ref } from 'vue';
import { ChevronRight, ShieldCheck, LockKeyhole } from 'lucide-vue-next';
import { useControl, label, clock, short } from './store';
import { labels, paths } from '../src/pages';
import Technical from './Technical.vue';
import D2Plan from './D2Plan.vue';
const props = defineProps<{ id: number }>();
const feature = computed(() => s.value.capabilities[props.id - 1]);
const actions: Record<number, string[]> = {
  2: ['补读原作'],
  3: ['提取人格'],
  4: ['修订档案'],
  5: ['添加证据'],
  6: ['提交独立首判', '提交本人裁决'],
  7: ['生成样本', '编辑', '导出'],
  8: ['冻结版本'],
  9: ['开始训练', '从断点续训'],
  11: ['合并', '转换', '量化', '打包'],
  12: ['开始盲比', '提交评分'],
  13: ['加载模型', '切换版本', '回退模型'],
  15: ['进入纯模型体验', '发送'],
  16: ['进入人格增强体验', '发送'],
  17: ['进入完整 Rel 体验', '发送'],
};
const requires: Record<number, string[]> = {
  2: ['卷章目录', '来源授权', '可唯一定位的阅读记录'],
  3: ['已定位的原文', '行为与条件标注', '反例核对'],
  4: ['证据链', '时期与适用范围', '档案修订记录'],
  5: ['阅读许可', '引用许可', '衍生使用许可'],
  6: ['独立审核身份', '候选隔离', '裁决服务'],
  7: ['来源与许可', '样本家族分区', '独立审核'],
  8: ['冻结清单', '版本指纹', '撤回影响核查'],
  11: ['同源输入版本', '转换工具验证', '独立回退包'],
  12: ['合格候选', '隔离评估环境', '独立判定'],
  15: ['合格人格包', '推理服务', '身份隔离'],
  16: ['合格人格包', '知识与档案授权', '外部记忆关闭证据'],
  17: ['独立集成授权', '隔离环境', '访问权限验证'],
};
const bjFormat = new Intl.DateTimeFormat('zh-CN', { timeZone: 'Asia/Shanghai', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23' });
const beijing = (v?: number) => typeof v === 'number' && Number.isFinite(v) ? bjFormat.format(new Date(v * 1000)) : '未记录';
const d = useControl(),
  s = computed(() => d.snapshot!),
  t = computed(() => s.value.task),
  r = computed(() => s.value.resources.release),
  w = computed(() => s.value.policies.window),
  own = computed(() => s.value.control),
  seconds = ref(180),
  margin = ref(10),
  exclusive = ref(false);
const operations = ['task.pause', 'task.continue', 'task.save_exit', 'task.resume', 'task.cancel'];
const status = computed(() =>
  s.value.policies.reason
    ? s.value.errors[s.value.policies.reason]
    : '独占时段已确认，仅限一次自检。',
);
function plan() {
  d.prepare('window.set', {
    seconds: seconds.value,
    margin: margin.value,
    exclusive: exclusive.value,
  });
  exclusive.value = false;
}
const summary = computed(() =>
  [
    'ML01 无模型自检 · ' + s.value.buildId + ' · 核验 ' + clock(s.value.observedAt),
    '控制 v' +
      own.value.version +
      ' · 运行 ' +
      label(own.value.run) +
      ' · 审核 ' +
      label(own.value.review),
    t.value
      ? '任务 ' +
        short(t.value.taskId) +
        ' · 尝试 ' +
        t.value.attemptId +
        ' · ' +
        label(t.value.phase) +
        ' · 已存 ' +
        t.value.durableStep
      : '没有自检记录',
    '资源' + label(s.value.resources.slot) + ' · GPU 未使用 · 事件 #' + s.value.cursor,
    'ML01 ' + s.value.verification.ML01.status + ' · ML02 未验证。不得重复派发未决操作。',
    d.tech?.priorReview?.status ?? 'D0、D1 记录待核',
    'M17 ' + s.value.verification.ML01.gpu + ' · M22 ' + s.value.verification.ML01.owner,
    ...techSummary(),
    ...own.value.changes
      .slice(-4)
      .map((c) => clock(c.at) + ' ' + label(c.action) + ' · ' + label(c.scope) + ' v' + c.version),
  ].join('\n'),
);
function techSummary() {
  const x = d.tech;
  if (!x || x.viewOnly) return ['技术协议待核。'];
  const t = x.task;
  return [
    (d.online ? '最近核验' : '离线旧记录') +
      ' · ' +
      (x.mode === 'fixture' ? '虚构回执 ' + x.experimentId + ' r' + x.revision : '无真实实验'),
    x.technicalVerdict + ' · ' + x.rollbackState + ' · ' + x.releaseState,
    ...(x.plan
      ? [
          x.plan.status +
            (x.plan.digest
              ? ' · 预案 r' + x.plan.revision + ' · ' + x.plan.digest.slice(0, 12)
              : '') +
            ' · 未冻结，禁止下载和执行',
        ]
      : []),
    '策略 v' +
      x.policyVersion +
      ' · 最迟让行 ' +
      clock(x.deadline ?? undefined) +
      ' · ' +
      x.collaboration,
    ...(t
      ? [
          t.stepId + ' ' + t.unitId + ' · 输入 ' + short(x.inputDigest!) + ' · 尝试 ' + t.attemptId,
          '任务 ' + t.taskId + ' · 操作 ' + t.operationId,
          '无可恢复技术断点或下一批。',
        ]
      : []),
    x.next,
  ];
}
async function copy() {
  try {
    await navigator.clipboard.writeText(summary.value);
    d.note = '已复制脱敏摘要，未外发。';
  } catch {
    d.note = '请选中文字手动复制。';
  }
}
</script>
<template>
  <Technical
    v-if="
      d.tech && (id === 8 || (!d.tech.viewOnly && [18, 11, 10, 13, 19, 1, 9, 12, 14].includes(id)))
    "
    :key="String(d.tech.revision)"
    :id="id"
    :x="d.tech"
  />
  <template v-if="d.tech?.plan && d.tech.dossier && !d.tech.viewOnly">
    <details v-if="d.tech.realExecution && [1,18,19].includes(id)" class="panel section">
      <summary>查看历史 D2 预案（当时的缺口与估算，不是本机实时进度）</summary>
      <D2Plan :id="id" :plan="d.tech.plan" :d="d.tech.dossier" />
    </details>
    <D2Plan v-else :id="id" :plan="d.tech.plan" :d="d.tech.dossier" />
  </template>
  <template v-if="id === 1">
    <div class="grid wide">
      <section class="hero">
        <img src="/glass.png" alt="" />
        <div>
          <strong class="good">●　控制服务自检</strong>
          <h2>
            {{
              !d.online
                ? '状态待核'
                : t
                  ? label(t.phase) + ' · 已存 ' + t.durableStep + ' / 100'
                  : w && !s.policies.held
                    ? '可以预检编号任务'
                    : '先确认独占时段'
            }}
          </h2>
          <RouterLink :to="t ? '/monitor' : s.policies.held ? '/settings' : '/handoff'"
            >{{ t ? '查看进度与完整点' : s.policies.held ? '前往系统设置' : '前往交接中心'
            }}<ChevronRight
          /></RouterLink>
        </div>
      </section>
      <section class="panel queue">
        <h3>本人操作</h3>
        <button @click="$router.push('/settings')">管理独占时段<ChevronRight /></button>
        <button @click="$router.push('/handoff')">自检、接管与查回执<ChevronRight /></button>
        <button @click="$router.push('/validation')">核对验收与技术验证<ChevronRight /></button>
      </section>
    </div>
    <div class="line exp">
      <h2>体验维多利加</h2>
      <small>三种模式分别核对条件</small>
    </div>
    <div class="grid three">
      <section v-for="i in [15, 16, 17]" :key="i" class="panel mode" :class="'m' + (i - 15)">
        <div class="line">
          <img :src="'/mark' + (i - 15) + '.png'" alt="" width="54" /><em>未接入</em>
        </div>
        <h2>{{ labels[i - 1] }}</h2>
        <p>{{ s.capabilities[i - 1].reason }}</p>
        <button disabled><LockKeyhole />进入体验</button
        ><RouterLink :to="paths[i - 1]">查看条件</RouterLink>
      </section>
    </div>
  </template>
  <template v-if="id === 14">
    <div class="grid split">
      <section class="panel">
        <h2>批准一次自检</h2>
        <p>
          范围仅限处理编号 1 至 100。通常每项休止约 0.65 秒，每 10
          项保存一次。时段从确认时开始，不跨午夜，不自动续期。
        </p>
        <div class="line fields">
          <label
            >独占时长（秒）<input type="number" min="7" max="3600" v-model.number="seconds"
          /></label>
          <label
            >退出余量（秒）<input type="number" min="5" max="60" v-model.number="margin"
          /></label>
        </div>
        <p>退出前至少预留 5 秒供保存、进程退出和锁核验。停止后须重新确认时段。</p>
        <label class="tick"
          ><input
            v-model="exclusive"
            type="checkbox"
          />我确认本中心可独占该时段，与第六阶段无重叠。</label
        >
        <div class="actions">
          <button
            class="primary"
            :disabled="!exclusive || !d.writable || !!d.reason('window.set')"
            @click="plan"
          >
            确认独占时段
          </button>
          <button :disabled="!w || !d.writable" @click="d.prepare('dispatch.hold')">
            停止派发
          </button>
          <button :disabled="!w || !d.writable" @click="d.prepare('window.revoke')">
            撤回本次许可
          </button>
        </div>
        <p class="gold">
          {{ d.reason('window.set') || '撤回会使未完成任务的恢复点失效。要保留进度，请立即让行。' }}
        </p>
      </section>
      <section class="panel">
        <h2>当前授权</h2>
        <p>{{ status }}</p>
        <p v-if="w">
          {{ s.policies.held ? '上次时段已停用' : '已批准时段' }} · 本地时间 {{ clock(w.start) }} 至
          {{ clock(w.end) }}<br />停止领取不晚于 {{ clock(w.end - w.margin) }}<br />退出余量
          {{ w.margin }} 秒
        </p>
        <div class="row">
          本人配对 <span>{{ d.online ? '有效' : '待核' }}</span>
        </div>
        <div class="row">
          策略版本 <span>v{{ s.policies.revision }}</span>
        </div>
        <div class="row">协作额度 <span>未知 · 未接入</span></div>
        <RouterLink to="/handoff">查看接管与自检 <ChevronRight /></RouterLink>
      </section>
    </div>
  </template>
  <template v-if="id === 19">
    <div class="grid split">
      <section class="panel">
        <div class="line">
          <h2>控制服务自检</h2>
          <em>仅 CPU</em>
        </div>
        <p>
          顺序处理编号 1–100，核对唯一提交、断点和资源释放。输入版本 {{ short(s.inputVersion) }}。
        </p>
        <div class="row">
          独占时段
          <RouterLink to="/settings"
            >{{ w && !s.policies.held ? clock(w.start) + ' 至 ' + clock(w.end) : '前往确认' }}
            <ChevronRight
          /></RouterLink>
        </div>
        <p v-if="d.reason('selfcheck.start')">
          {{
            s.resources.slot === 'busy'
              ? '当前自检正在占用执行器，不能重复启动。'
              : d.reason('selfcheck.start')
          }}
        </p>
        <div class="actions">
          <button
            class="primary"
            :disabled="!d.writable || !!d.reason('selfcheck.start')"
            @click="d.prepare('selfcheck.start')"
          >
            开始自检
          </button>
          <RouterLink to="/monitor">查看自检监控 <ChevronRight /></RouterLink>
        </div>
      </section>
      <section class="panel">
        <div class="line">
          <h2>本人接管</h2>
          <em>v{{ own.version }}</em>
        </div>
        <p>协作未接入，额度未知。接管不重启任务。</p>
        <div class="row" v-for="scope in ['run', 'review'] as const" :key="scope">
          <span
            >{{ label(scope) }} <small>{{ label(own[scope]) }}</small></span
          >
          <button
            :disabled="!d.writable"
            @click="
              d.prepare(own[scope] === 'mine' ? 'control.handover' : 'control.takeover', { scope })
            "
          >
            {{
              own[scope] === 'mine'
                ? '交还本地自主'
                : scope === 'run'
                  ? '接管训练控制'
                  : '接管审核控制'
            }}
          </button>
        </div>
        <button
          v-if="own.run === 'mine' && own.review === 'mine'"
          :disabled="!d.writable"
          @click="d.prepare('control.handover', { scope: 'all' })"
        >
          全部交还本地自主
        </button>
        <button
          v-else
          :disabled="!d.writable"
          @click="d.prepare('control.takeover', { scope: 'all' })"
        >
          全部接管
        </button>
      </section>
    </div>
  </template>
  <template v-if="id === 10 || id === 19">
    <section class="panel section">
      <div class="line">
        <h2>{{ t ? '编号自检 · ' + label(t.phase) : '尚无自检任务' }}</h2>
        <RouterLink v-if="id === 10" to="/handoff">前往交接中心 <ChevronRight /></RouterLink>
      </div>
      <template v-if="t">
        <small
          >{{ t.taskId }}　尝试 {{ t.attemptId }}　心跳 {{ clock(t.heartbeatAt) }}　任务修订
          {{ t.taskRevision }}</small
        >
        <div class="track">
          <span>已处理</span><progress :value="t.observedStep" max="100"></progress
          ><strong>{{ t.observedStep }} / 100</strong>
        </div>
        <div class="track saved">
          <span>已保存</span><progress :value="t.durableStep" max="100"></progress
          ><strong>{{ t.durableStep }} / 100</strong>
        </div>
        <p v-if="t.observedStep > t.durableStep" class="gold">
          第 {{ t.durableStep + 1 }}–{{ t.observedStep }} 项未提交，共
          {{ t.observedStep - t.durableStep }} 项。
        </p>
        <p v-if="t.reasonCode">{{ s.errors[t.reasonCode] || t.reasonCode }}</p>
        <p v-if="t.phase === 'paused'">暂停仍占用执行器和文件锁。需要释放时选择保存并退出。</p>
        <p v-if="t.phase === 'stopped'">
          下一项 {{ t.durableStep + 1 }}。{{
            d.reason('task.resume') || '确认时核对原输入和完整点。'
          }}
          <RouterLink to="/settings">管理时段</RouterLink>
        </p>
        <p v-if="own.run === 'other'">当前窗口没有运行控制权。请先在交接中心接管。</p>
        <div class="actions">
          <button
            v-for="a in operations"
            :key="a"
            :title="d.reason(a)"
            :disabled="!d.writable || !!d.reason(a)"
            @click="d.prepare(a)"
          >
            {{ label(a) }}
          </button>
        </div>
      </template>
      <p v-if="id === 10">
        损失、梯度与学习率均不适用。{{ d.gap ? '事件流曾有缺口，已请求完整快照。' : '' }}
      </p>
      <p v-if="id === 10 && w && !s.policies.held">
        本地时间 {{ clock(w.end - w.margin) }} 前停止领取新项，预留
        {{ w.margin }} 秒退出。紧急让行无需等到该时刻。
      </p>
    </section>
  </template>
  <div class="grid" v-if="[1, 10, 14, 19].includes(id)">
    <section class="panel">
      <div class="line">
        <h3>自检释放核验</h3>
        <em>{{ label(s.resources.slot) }}</em>
      </div>
      <div class="row">
        进程树 <span>{{ r ? (r.process ? '已退出' : '待核') : '尚无释放回执' }}</span>
      </div>
      <div class="row">
        文件锁 <span>{{ r ? (r.locks ? '可重新取得' : '待核') : '尚无释放回执' }}</span>
      </div>
      <div class="row">GPU <span>未使用 · 本次不适用</span></div>
      <small v-if="r">{{ clock(r.checkedAt) }}　回执 {{ r.releaseId }}</small>
    </section>
    <section v-if="id === 19" class="panel">
      <div class="line">
        <h3>脱敏摘要与接管差异</h3>
        <button @click="copy">复制摘要</button>
      </div>
      <pre>{{ summary }}</pre>
      <small>仅在本机预览。未连接协作方，不能向其交还。</small>
    </section>
    <section v-else-if="id === 10" class="panel">
      <h3>尝试与恢复</h3>
      <div v-for="a in s.attempts" :key="a.attemptId" class="row">
        <span>尝试 {{ a.attemptId }} · 从 {{ a.startStep }} 开始</span>
        <span
          >{{ label(a.phase || 'busy')
          }}{{ a.reasonCode ? ' · ' + s.errors[a.reasonCode] : '' }}</span
        >
      </div>
      <p v-if="!s.attempts.length">在交接中心确认开始后显示。</p>
    </section>
    <section v-else class="panel">
      <h3>{{ id === 1 ? '运行条件' : '资源来源与版本' }}</h3>
      <p>{{ status }}</p>
      <p v-if="id === 14">
        {{ s.buildId }} · 账本 v{{ s.schema }} · 实例 {{ short(s.instanceId)
        }}<br />只检查项目盘余量、自有 Job Object 与文件锁。
      </p>
      <p v-else>仅开放无模型自检。普通暂停仍占资源。立即让行会停止派发，优先退出。</p>
      <RouterLink :to="id === 14 ? '/versions' : '/training'"
        >{{ id === 14 ? '核对构建' : '查看控制预检' }} <ChevronRight
      /></RouterLink>
    </section>
  </div>
  <div v-if="id === 10" class="grid">
    <section class="panel">
      <h3>完整清单</h3>
      <p v-if="!s.checkpoints.length">尚无已登记的完整点。</p>
      <div class="row" v-for="p in s.checkpoints" :key="p.id">
        <span :title="p.id">{{ clock(p.at) }} · 尝试 {{ p.attemptId }} · {{ p.step }} 项</span
        ><span>{{ p.valid ? '合计 ' + p.total : '已失效' }}</span>
      </div>
    </section>
    <section class="panel">
      <h3>最近事件</h3>
      <div class="row" v-for="e in s.events.slice().reverse()" :key="e.eventId">
        <small>#{{ e.eventId }}　{{ clock(e.at) }}</small
        ><span>{{ label(e.kind) }} {{ e.step ?? '' }}</span>
      </div>
    </section>
  </div>
  <section class="panel" v-if="id === 19 || id === 1">
    <div class="line">
      <h3>最近操作</h3>
      <RouterLink v-if="id === 1" to="/handoff">查看回执 <ChevronRight /></RouterLink>
    </div>
    <p v-if="!s.operations.length">尚无操作回执。</p>
    <div class="row" v-for="o in s.operations.slice(0, id === 1 ? 3 : 20)" :key="o.operationId">
      <small
        >{{ clock(o.updatedAt) }}　{{ id === 19 ? o.operationId : short(o.operationId) }}</small
      >
      <span>{{ label(o.action) }} {{ o.attemptId ? '· 尝试 ' + o.attemptId : '' }}</span>
      <span>{{ label(o.status) }} {{ s.errors[o.reasonCode] }}</span>
    </div>
  </section>
  <section class="panel archive" v-if="id === 19">
    <h3>近期任务</h3>
    <p v-if="!s.history.length">尚无任务。</p>
    <div v-for="a in s.history" :key="a.taskId" class="row">
      <small>{{ a.taskId }}</small>
      <span v-if="a.kind === 'ml02.fixture'"
        >虚构 · r{{ a.revision }} · {{ a.unitId }} · {{ label(a.phase) }} · 尝试
        {{ a.attemptId }}</span
      >
      <span v-else>{{ label(a.phase) }} · 尝试 {{ a.attemptId }} · 完整点 {{ a.durableStep }}</span>
    </div>
  </section>
  <template v-if="id === 18">
    <div class="grid split">
      <section class="panel">
        <div class="line">
          <h2>ML01 本地控制服务</h2>
          <em>{{ s.verification.ML01.status }}</em>
        </div>
        <div class="row">
          本机配对与快照 <span>{{ d.online ? '本次已核对' : '连接待核' }}</span>
        </div>
        <div class="row">
          {{ t?.kind?.startsWith('ml02.') ? '最近技术任务（单次）' : '最近自检' }}
          <span>{{ t ? label(t.phase) + ' · 已存 ' + t.durableStep : '尚无本机任务' }}</span>
        </div>
        <div class="row">
          进程和文件锁
          <span>{{ r && r.process && r.locks ? '本次已核实释放' : label(s.resources.slot) }}</span>
        </div>
        <div class="row">
          M17 · GPU 释放 <span>{{ s.verification.ML01.gpu }}</span>
        </div>
        <div class="row">
          M22 · 本人操作 <span>{{ s.verification.ML01.owner }}</span>
        </div>
        <p>
          {{ s.verification.ML01.scope || '本人整体验收范围待核。' }} 记录位于
          {{ s.verification.ML01.evidence }}。
        </p>
        <RouterLink to="/handoff">查看控制回执 <ChevronRight /></RouterLink>
      </section>
      <section class="panel">
        <div class="line">
          <h2>{{ d.tech?.realExecution ? 'ML02 整体尚未验收' : 'ML02 未验证' }}</h2>
          <LockKeyhole />
        </div>
        <p>{{ d.tech?.realExecution ? d.tech.current : feature.reason }}</p>
        <template v-if="d.tech?.progressSummary">
          <p>当前北京时间：{{ beijing(d.displayEpoch) }}<br />最近一次状态快照（北京时间）：{{ beijing(s.observedAt) }}</p>
          <div v-for="r in d.tech.progressSummary" :key="r.label" class="ml02-progress-row">
            <div class="line"><strong>{{ r.label }}</strong><span>{{ r.state }}</span></div>
            <p>{{ r.detail }}</p>
          </div>
          <p><strong>下一步：</strong>{{ d.tech.next }}</p>
        </template>
        <div class="row" v-for="reason in d.tech?.reasons" :key="reason">
          {{ reason }}<em>受阻</em>
        </div>
        <p>
          {{ d.tech?.priorReview?.status }}　{{ d.tech?.priorReview?.baseline }}　{{
            d.tech?.priorReview?.date
          }}
        </p>
        <p>{{ d.tech?.conditionalTrial ? '已授权范围限技术验证，不是正式人格训练许可；独立效果仅认实际回执。' : '本人决定仅覆盖无模型接入。ML02 整体未验收，虚构演练不计分。' }}</p>
      </section>
    </div>
  </template>
  <template v-else-if="actions[id]">
    <div class="grid split">
      <section class="panel">
        <div class="line">
          <h2>{{ id === 9 ? '训练控制预检' : id === 13 ? '模型版本' : labels[id - 1] }}</h2>
          <em>业务未接入</em>
        </div>
        <p>{{ feature.reason }}</p>
        <template v-if="id === 9">
          <div class="row">
            运行控制 <span>{{ label(own.run) }} · v{{ own.version }}</span>
          </div>
          <div class="row">
            自检时段 <span>{{ status }}</span>
          </div>
          <div class="row">
            共享资源 <span>{{ label(s.resources.slot) }} · 模型资源未验证</span>
          </div>
          <div class="row">
            自检预检 <span>{{ d.reason('selfcheck.start') || '可在交接中心申请' }}</span>
          </div>
        </template>
        <p v-if="id === 6">
          审核控制 {{ label(own.review) }} · v{{ own.version }}。独立审核状态未核实。
        </p>
        <p v-if="id >= 15 && id <= 17">技术验证包无体验权限。改名、缓存和直达地址均不能授权。</p>
        <p v-if="id >= 2 && id <= 7">本页不读取技术留出，不接收技术实验结果。</p>
        <p v-if="id === 11">{{ d.tech?.realExecution ? '技术构建与实测以上方回执为准，最终交付与正式人格训练未放行。' : '预定路线为同源模型、合并、NVFP4 量化与本地打包。各步骤均未执行。' }}</p>
        <div class="actions">
          <button v-for="a in actions[id]" :key="a" disabled><LockKeyhole />{{ a }}</button>
        </div>
      </section>
      <section class="panel">
        <template v-if="id === 13">
          <h3>本地控制服务版本</h3>
          <div class="row">
            服务 / 页面 <span>{{ s.buildId }} / {{ s.frontBuild }}</span>
          </div>
          <div class="row">
            账本结构 <span>v{{ s.schema }}</span>
          </div>
          <div class="row">
            数据世代 <small>{{ s.dataEpoch }}</small>
          </div>
          <div class="row">
            恢复状态
            <span>{{
              s.policies.restored
                ? '还原副本待核'
                : s.resources.slot === 'pending'
                  ? '释放待核'
                  : '启动核查已结束'
            }}</span>
          </div>
        </template>
        <template v-else-if="id === 9"
          ><h3>无模型检查</h3>
          <p>自检只使用固定编号。确认控制条件后，仍须本人单独批准训练。</p></template
        >
        <template v-else
          ><h3>尚缺的条件</h3>
          <div v-for="item in requires[id]" :key="item" class="row">{{ item }}<LockKeyhole /></div
        ></template>
        <RouterLink :to="paths[feature.nextPage - 1]"
          >前往{{ labels[feature.nextPage - 1] }} <ChevronRight
        /></RouterLink>
      </section>
    </div>
  </template>
</template>
