<script setup lang="ts">
import { ref, computed, watch, nextTick } from 'vue';
import { useRoute } from 'vue-router';
import { Menu, X, Pause, LockKeyhole, ShieldCheck, RefreshCw, BookOpen } from 'lucide-vue-next';
import { labels, paths, groups, icons, isExperience } from '../src/pages';
import { useControl, clock, short, label, build } from './store';
const d = useControl(),
  route = useRoute(),
  nav = ref(false),
  code = ref(''),
  modal = ref<HTMLDialogElement>();
const s = computed(() => d.snapshot),
  page = computed(() => Number(route.meta.id));
const notes: Record<string, string> = {
  'ml02.env.window': '只给原监督器的纯 CPU 环境检查设定独占时段，不加载权重。',
  'ml02.env.build': '用同一 Job、同一训练 Python 做纯 CPU 启动核对，不发问题、不训练。',
  'ml02.v2p.window':'此票仅限 V2 实物坐标核验，不能启动训练、O 或 N0。',
  'ml02.v2p.build':'在本机 ML01 已确认时段内，用冻结 GGUF 核 40 个适配位置；不更新正式模型。',
  'ml02.v2s.window':'仅给一次独立 SSD 暂存的技术映射核验设定原独占时段。',
  'ml02.v2s.build':'已核双分片；低内存时退出，不发送问题或训练。',
  'ml02.v2w.window':'仅给有内存驻留上限的实物坐标核验设原独占时段。',
  'ml02.v2w.build':'仅训练子进程14 GiB工作集上限；保留原显存、内存与让行保护，不发题不训练。',
  'ml02.v2a.window':'仅为一次精确40个投影的技术核验设原独占时段。',
  'ml02.v2a.build':'严格按完整路径安装80个适配张量并逐项核验；不授权训练或发问。',
  'ml02.v2g.window':'仅为核验40个真实投影设原独占时段。',
  'ml02.v2g.build':'以原生检查点模式装配，逐投影取回核验；不反传、不训练、不发题。',
  'ml02.o.window':'仅限同一时段内的 O 原包独立只读首答。',
  'ml02.o.build':'仅运行一次合成开发对照。既有服务不动。',
  'ml02.n0.window':'仅限只读 RadixArk 输入的 N0 CPU 构建。',
  'ml02.n0.build':'本机 CPU 构建全新 N0，不覆盖原模型，不进行训练。',
  'd1.select': '在此隔离实例的全部页面切换测试修订。保留原回执，原确认失效，不继承证据。',
  'd1.record':
    '只在测试账本登记一条虚构回执。无文件、执行器、GPU 或模型操作。重复提交不能增加尝试。',
  'd1.reconnect': '仅模拟协作方恢复可用。控制人不变，不连接外部服务。',
  'selfcheck.start': '仅处理虚构编号 1 至 100，每 10 项存档。关页后继续，到期自动收尾。',
  'task.resume': '仅从清单下一项恢复，生成新的尝试号。',
  'task.pause': '到安全边界才暂停。执行器和锁仍可能占用。',
  'task.continue': '使用当前执行器和原尝试号继续。',
  'task.cancel': '结束任务，保留已提交记录。取消后不能继续。',
  'task.save_exit': '保存剩余编号并退出。核实进程与文件锁后才可恢复。',
  'control.takeover': '其他窗口的旧确认将失效。接管不会重启任务，也不会获得资料权限。',
  'control.handover': '仅交还本地自主。不会启动新任务，也不会联系协作方。',
  'window.revoke': '停止当前任务并使其恢复点失效。要保留进度，请改用立即让行。',
  'dispatch.hold': '停止派发并让当前执行器收尾。继续前须重新批准时段。',
  'window.set': '仅用于一次无模型编号自检，从确认时刻开始。不得与第六阶段重叠。',
};
watch(
  () => d.intent,
  async (v) => {
    await nextTick();
    if (v) modal.value?.showModal();
    else modal.value?.close();
  },
);
watch(page, (id) => d.setPage(id), { immediate: true });
watch(page, async () => {
  nav.value = false;
  await nextTick();
  document.querySelector('h1')?.focus({ preventScroll: true });
});
const status = computed(() => s.value?.operations.find((o) => o.operationId === d.recent));
function pair() {
  void d.pair(code.value);
  code.value = '';
}
</script>
<template>
  <div @keydown.esc="nav = false">
    <main class="pair" v-if="!d.paired">
      <form @submit.prevent="pair" class="panel">
        <img src="/book.png" width="52" alt="" />
        <p class="gold">维多利加 · 本地控制服务</p>
        <h1>配对这台电脑</h1>
        <p>
          从「启动维多利加研究中心」取得一次性配对码。已打开启动器时，按 1
          获取新码。刷新或换窗口需重新配对。
        </p>
        <label
          >10 位配对码<input
            type="password"
            inputmode="numeric"
            autocomplete="off"
            autofocus
            maxlength="10"
            pattern="[0-9]{10}"
            required
            v-model="code"
        /></label>
        <button class="primary" :disabled="d.busy">打开工作台</button>
        <p v-if="d.note" role="alert">{{ d.note }}</p>
        <small>{{ build }} · 浏览器无法连接时，在启动器按 3 立即让行。</small>
      </form>
    </main>
    <template v-else>
      <div class="shade" v-if="nav" @click="nav = false"></div>
      <aside :class="{ expanded: nav }">
        <div class="brand">
          <img src="/book.png" alt="" width="44" />
          <div>维多利加<small>模型研究与训练中心</small></div>
          <button class="mobile" aria-label="关闭导航" @click="nav = false"><X /></button>
        </div>
        <nav aria-label="研究中心">
          <section v-for="(ids, group) in groups" :key="group">
            <small>{{ group }}</small>
            <button
              v-for="id in ids"
              :key="id"
              :aria-current="page === id ? 'page' : undefined"
              :aria-label="labels[id - 1]"
              @click="
                $router.push(paths[id - 1]);
                nav = false;
              "
            >
              <component :is="icons[id - 1]" /><span>{{
                id === 18 ? '技术可行性验证' : id === 19 ? '自主推进与交接' : labels[id - 1]
              }}</span>
              <small v-if="isExperience(id)"><LockKeyhole /></small>
            </button>
          </section>
        </nav>
        <button
          :aria-current="page === 14 ? 'page' : undefined"
          @click="
            $router.push('/settings');
            nav = false;
          "
        >
          <component :is="icons[13]" />系统设置
        </button>
      </aside>
      <div class="shell" :inert="nav">
        <header>
          <button class="mobile" aria-label="打开导航" @click="nav = true"><Menu /></button>
          <div class="source">
            <em>本地控制服务</em
            ><span :class="{ good: d.online }">{{ d.online ? '已连接' : '离线或已过期' }}</span>
          </div>
          <span class="priority"><ShieldCheck />第六阶段优先</span>
          <RouterLink to="/handoff">本人接管</RouterLink>
          <button class="yield" :disabled="d.yielding" @click="d.send(true)">
            立即让行<Pause />
          </button>
        </header>
        <main>
          <div class="heading">
            <h1 tabindex="-1">{{ labels[page - 1] }}</h1>
            <small>UI{{ String(page).padStart(2, '0') }} · {{ d.tech?.conditionalTrial ? '本机技术验证' : '无模型' }}</small>
            <div class="tools">
              <small>最近核验 {{ clock(s?.observedAt) }}</small
              ><button @click="d.refresh" aria-label="重新读取"><RefreshCw /></button>
            </div>
          </div>
          <div v-if="!d.online" class="alert" role="alert">
            连接待核，最后记录可能过期。无法判断任务是否已停。可在启动器按 3 立即让行。
          </div>
          <div class="alert" v-if="d.unknown">
            结果待核 {{ d.unknown }} <button @click="d.lookup()">查原操作</button>
          </div>
          <template v-if="s">
            <div class="bar">
              <span
                >{{
                  s.task
                    ? short(s.task.taskId) +
                      ' / 尝试 ' +
                      s.task.attemptId +
                      ' · ' +
                      label(s.task.phase)
                    : '尚无自检任务'
                }}　资源{{ label(s.resources.slot) }}</span
              ><span
                >运行控制 {{ label(s.control.run) }} · v{{ s.control.version }}　事件 #{{
                  s.cursor
                }}</span
              >
            </div>
            <div
              class="tech-source"
              :class="{ fixture: d.pairedMode === 'fixture' }"
              data-testid="source"
            >
              <strong
                >{{ !d.online ? '离线 · 最后观测 · ' : ''
                }}{{
                  d.pairedMode === 'fixture'
                    ? '隔离测试 · 全部技术回执为虚构'
                    : d.pairedMode === 'local'
                      ? '本机正式模式'
                      : '来源待核'
                }}</strong
              >
              <span>实例 {{ short(s.instanceId) }} · 世代 {{ short(s.dataEpoch) }}</span>
              <span v-if="d.tech"
                >{{
                  d.tech.mode === 'fixture'
                    ? d.tech.experimentId + ' · r' + d.tech.revision
                    : d.tech.realExecution ? 'ML02 已有真实技术回执' : 'ML02 尚无真实回执'
                }}
                · {{ d.tech.conditionalTrial ? '正式人格训练未放行' : '真实执行关闭' }}</span
              >
              <span v-if="d.tech?.plan" data-testid="d2-state"
                >{{ d.tech.realExecution ? '历史预案：' : '' }}{{ d.tech.plan.status }}
                {{ d.tech.plan.revision ? '· 预案 r' + d.tech.plan.revision : '' }}</span
              >
              <span v-else-if="!d.tech">ML02 协议不兼容 · 技术入口停用，仍可核查 ML01 或让行</span>
            </div>
            <div class="alert" v-if="s.resources.slot === 'pending'">
              释放待核，禁止派发。请到交接中心查看未核项。
            </div>
            <div role="status" class="hint line feedback" v-if="d.note">
              <span>{{
                status && d.note.includes(short(status.operationId))
                  ? label(status.action) +
                    ' · ' +
                    label(status.status) +
                    ' · ' +
                    short(status.operationId)
                  : d.note
              }}</span>
              <button class="link" aria-label="收起提示" @click="d.note = ''"><X /></button>
            </div>
            <router-view v-slot="{ Component }"
              ><KeepAlive><component :is="Component" :key="page" :id="page" /></KeepAlive
            ></router-view>
          </template>
          <footer>
            <BookOpen /> {{ build }} · ML01 {{ s?.verification.ML01.status ?? '待核' }} · ML02
            未验证 · {{ d.tech?.priorReview?.status ?? 'D0、D1 记录待核'
            }}<button class="link" @click="d.logout">退出网页配对</button>
          </footer>
        </main>
      </div>
      <dialog ref="modal" @cancel.prevent="d.intent = undefined">
        <section v-if="d.intent && s">
          <h2>{{ label(d.intent.action) }}</h2>
          <p>{{ notes[d.intent.action] }}</p>
          <template v-if="d.intent.action.startsWith('d1.')">
            <p>
              隔离测试 · {{ d.intent.params.experimentId }} / r{{ d.intent.params.revision }} ·
              {{ d.intent.params.stepId }} {{ d.intent.params.unitId }} · 输入
              {{ short(String(d.intent.params.inputDigest)) }}
            </p>
            <p>
              控制 v{{ d.intent.expectedControlVersion }} · 策略 v{{ d.intent.policy }} · 最迟让行
              {{ clock(d.tech?.deadline ?? undefined) }}
            </p>
            <p
              v-if="
                !d.tech ||
                d.intent.policy !== s.policies.revision ||
                d.intent.fixtureVersion !== d.tech.fixtureVersion
              "
              class="alert"
            >
              修订、回执或时段已改变，原确认失效。当前 r{{ d.tech?.revision }}，策略 v{{
                s.policies.revision
              }}。
            </p>
          </template>
          <p v-if="d.intent.action.startsWith('task.')">
            任务 {{ d.intent.targetRef }} · 版本 {{ d.intent.expectedRevision }}
          </p>
          <p v-if="d.intent.action === 'selfcheck.start' || d.intent.action === 'task.resume'">
            输入 {{ short(s.inputVersion) }} · 窗口截至 {{ clock(s.policies.window?.end) }} · 预留
            {{ s.policies.window?.margin }} 秒退出
          </p>
          <p v-if="d.intent.params.seconds">
            从现在起 {{ d.intent.params.seconds }} 秒，预留 {{ d.intent.params.margin }} 秒退出。
          </p>
          <p v-if="d.intent.params.scope">
            {{ label(String(d.intent.params.scope)) }} · 当前控制版本
            {{ d.intent.expectedControlVersion }}
          </p>
          <p v-if="d.intent.action === 'task.resume' && s.task">
            完整点 {{ s.task.durableStep }}，下一项 {{ s.task.durableStep + 1 }}
          </p>
          <template v-if="d.intent.action === 'control.handover'">
            <p>仅交还选定范围，已批准的任务仍按原时段运行。请核对最近接管记录。</p>
            <div v-for="c in s.control.changes.slice(-3)" class="row" :key="c.version">
              <small>v{{ c.version }}　{{ clock(c.at) }}</small
              >{{ label(c.action) }} · {{ label(c.scope) }}
            </div>
          </template>
          <small>操作号 {{ d.intent.operationId }} · 45 秒内有效</small>
          <p v-if="d.intent.expectedControlVersion !== s.control.version" class="alert">
            控制版本已变，旧操作将被拒绝。
          </p>
          <div class="actions">
            <button autofocus @click="d.intent = undefined">返回</button
            ><button class="primary" :disabled="!d.online || d.busy" @click="d.send()">
              {{
                d.intent.action === 'window.set' ? '确认独占时段' : '确认' + label(d.intent.action)
              }}</button
            ><button class="yield" @click="d.send(true)">立即让行</button>
          </div>
        </section>
      </dialog>
    </template>
  </div>
</template>
