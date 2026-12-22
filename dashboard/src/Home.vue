<script setup lang="ts">
import { enter } from './sessions';
import { useRouter } from 'vue-router';
import { computed } from 'vue';
import { useDesk } from './store';
import { modes, labels, paths } from './pages';
import { ChevronRight, LockKeyhole } from 'lucide-vue-next';
import { useTrial } from './trial';
const t = useTrial();
const d = useDesk(),
  router = useRouter();
const available = computed(() => [15, 16, 17].filter((id) => !d.block(id)).length);
const unknown = computed(
  () =>
    d.stale ||
    d.pendingOp ||
    ['等待时段', '释放待核', '请求失联', '进程待核', '显存待核'].includes(d.scene) ||
    ['释放待核', '请求未确认'].includes(d.phase),
);
</script>
<template>
  <div class="grid wide">
    <section class="hero">
      <img src="/glass.png" alt="" />
      <div>
        <strong :class="d.limit ? 'gold' : 'good'"
          >●　{{ available ? '可以开始对话' : d.status }}</strong
        >
        <h2>
          {{
            d.session
              ? '当前体验尚未结束'
              : d.phase === '释放待核'
                ? '仍在等待资源释放回执'
                : d.phase === '请求未确认'
                  ? '让行请求送达情况未知'
                  : available === 3
                    ? '三个体验入口已就绪'
                    : available
                      ? '专属模型已就绪'
                      : d.stale
                        ? '当前状态未知'
                        : d.occupied
                          ? '当前任务正在占用显卡'
                          : d.shared || '暂无可用体验'
          }}
        </h2>
        <button class="link" @click="$router.push('/monitor')">查看任务与限制 <ChevronRight /></button>
        <small>{{
          available
            ? '请选择下方体验入口'
            : d.canYield
              ? '可立即让行'
              : d.unavailable || '无可让行任务或已提交'
        }}</small>
      </div>
    </section>
    <section class="panel queue">
      <div class="line">
        <h3>
          待本人处理 <em>{{ d.pending.length }} 项</em>
        </h3>
        <RouterLink to="/review">查看 ›</RouterLink>
      </div>
      <button
        v-for="q in d.pending"
        @click="
          d.selected = d.queue.indexOf(q);
          d.filter = '全部';
          $router.push('/review');
        "
      >
        {{ q.title }} {{ q.decision }} <ChevronRight />
      </button>
      <p v-if="!d.pending.length">暂无待办</p>
    </section>
  </div>
  <div class="line exp">
    <h2>体验维多利加</h2>
    <span>一次只能进入一个对话</span
    ><label class="version"
      >当前模型　<select
        aria-label="当前模型"
        :disabled="!!d.session || d.starting || d.closing"
        :value="d.version"
        @change="d.choose(($event.target as HTMLSelectElement).value)"
      >
        <option v-for="v in ['v0.3', 'v0.2', 'v0.4']" :value="v">Victorique　{{ v }}</option>
        <optgroup label="仅演练禁用原因">
          <option v-for="v in ['N0', 'N1']" :value="v">{{ v }} · 技术包</option>
        </optgroup>
      </select></label
    >
  </div>
  <div class="grid three">
    <section v-for="(mode, i) in modes" class="panel mode" :class="'m' + i">
      <div class="line">
        <img :src="'/mark' + i + '.png'" alt="" width="68" /><em :class="{ yes: !d.block(15 + i) }">{{
          d.block(15 + i) || (d.session ? '当前会话' : '可以体验')
        }}</em>
      </div>
      <h2>{{ labels[14 + i] }}</h2>
      <p>{{ mode }}</p>
      <button :aria-label="labels[14 + i]" :disabled="!!d.block(15 + i)" @click="enter(15 + i, router)">
        <LockKeyhole v-if="d.block(15 + i)" />{{ d.session === 15 + i ? '返回会话' : '进入体验' }}
      </button>
    </section>
  </div>
  <section class="panel overview">
    <div class="line">
      <RouterLink to="/validation">技术验证 · 演示已通过 {{ t.count }}/8 ›</RouterLink
      ><span>{{ t.summary }}</span> <RouterLink to="/handoff">自主推进与交接 ›</RouterLink>
    </div>
    <p v-if="d.pendingOp || d.expired" class="alert">{{ d.opLabel }} · {{ d.limit }}</p>
    <details>
      <summary>
        ML01–ML10 · 真实阶段未验收　T04 / {{ d.attempt }} · {{ d.position }} · 控制 v{{
          d.controlVersion
        }}
      </summary>
      <p>{{ d.heartbeat }} · {{ d.opLabel }} · {{ d.releaseText }}</p>
      <div class="row" v-for="(p, i) in [19, 18, 2, 3, 6, 7, 9, 11, 12, 13]">
        <RouterLink :to="paths[p - 1]"
          >ML{{ String(i + 1).padStart(2, '0') }} ·
          {{
            [
              '本地控制与接管',
              '训练与重打包可行性',
              '原作自动阅读',
              '人格研究与证据',
              '独立审核与本人确认',
              '训练数据制作',
              '小规模专属模型训练',
              '重新量化与 Basalt 导入',
              '正式训练与综合评估',
              '正式版本与长期维护',
            ][i]
          }}</RouterLink
        ><span>{{ i < 2 ? '未验收' : '未核实' }}</span>
      </div>
    </details>
  </section>
  <div class="grid bottom">
    <section class="panel">
      <div class="line">
        <h3>最近活动</h3>
        <button class="link" @click="d.modal = '交接摘要'">交接摘要 ›</button>
      </div>
      <div class="event" v-for="(event, i) in d.events.slice(0, 3)">
        <time>{{ d.eventTimes[i] }}</time><span>{{ event }}</span
        ><span>{{
          event.includes('冻结')
            ? 'D03'
            : event.includes('体验')
              ? '会话'
              : event.includes('候选')
                ? d.version
                : 'T04'
        }}</span
        ><em>演示</em>
      </div>
    </section>
    <section class="panel">
      <div class="line">
        <h3>本中心资源</h3>
        <small>演示快照</small><RouterLink to="/monitor">监控 ›</RouterLink>
      </div>
      <template v-for="(v, i) in ['显存', '系统内存']"
        ><div class="line">
          {{ v
          }}<strong>{{
            unknown
              ? '未上报'
              : i
                ? '17.6 / 32 GB'
                : d.occupied
                  ? '11.1 / 12 GB'
                  : available
                    ? '8.4 / 12 GB'
                    : '0 / 12 GB'
          }}</strong>
        </div>
        <meter
          v-if="!unknown"
          :value="i ? 55 : d.occupied ? 92 : available ? 70 : 0"
          max="100"
          :aria-label="v"
      /></template>
      <div class="row">
        允许时段 <strong>{{ unknown ? '未确认' : '19:00–20:30' }}</strong>
      </div>
    </section>
  </div>
</template>
