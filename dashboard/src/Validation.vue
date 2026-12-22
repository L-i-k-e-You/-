<script setup lang="ts">
import { ref, computed, onActivated, nextTick } from 'vue';
import { CheckCircle2, AlertTriangle, Circle, FileText, ArrowRight } from 'lucide-vue-next';
import { tests, trialScenes, useTrial } from './trial';
import { paths, labels } from './pages';
import { useDesk } from './store';
import Pairs from './Pairs.vue';
const t = useTrial(),
  d = useDesk(),
  report = ref<HTMLElement>(),
  returning = ref(false);
const lock = computed(
  () =>
    d.unavailable ||
    (d.pendingOp
      ? '须先核对原操作回执'
      : d.occupied || d.phase === '量化中' || d.session || d.other
        ? '当前占用未释放，仅查看演示记录'
        : ''),
);
function openReport() {
  t.report = !t.report;
  if (t.report) nextTick(() => report.value?.focus());
}
function visit(i: number) {
  t.technical = i === 9;
  t.showPair = i === 12;
  returning.value = true;
}
onActivated(() => {
  if (returning.value) {
    nextTick(() => document.querySelector<HTMLButtonElement>('.steps [aria-current]')?.focus());
    returning.value = false;
  }
});
</script>
<template>
  <section class="panel bench">
    <div class="line">
      <strong class="gold">真实 ML01 / ML02 未验收</strong>
      <RouterLink to="/home">返回工作台</RouterLink>
      <button @click="openReport" :aria-expanded="t.report">
        <FileText />{{ t.report ? '收起' : '查看' }}演示报告
      </button>
    </div>
    <div class="line">
      <h2 aria-live="polite">演示已通过 {{ t.count }}/8 · {{ t.summary }}</h2>
      <label
        >验证场景
        <select
          aria-label="验证场景"
          :value="t.scenario"
          @change="t.select(($event.target as HTMLSelectElement).value)"
        >
          <option v-for="v in trialScenes">{{ v }}</option>
        </select></label
      >
    </div>
    <div class="segments">
      <span v-for="(_, i) in tests" :class="{ done: i < t.count, issue: i === t.fault }"></span>
    </div>
  </section>
  <section v-if="t.report" tabindex="-1" class="panel trialReport" ref="report">
    <h3>S01 / r{{ t.rev }} · 仅技术合成清单</h3>
    <Pairs />
    <p>
      {{ t.summary }}。未实测硬件、权重、训练、加载、推理和回退。即使演示全通过，真实任务也保持禁用。
    </p>
  </section>
  <div class="grid trial">
    <section class="panel steps">
      <div class="line">
        <h3>验证步骤</h3>
        <button v-if="t.count < 8" class="link" @click="t.index = t.count">定位当前步</button>
      </div>
      <button
        class="entry"
        v-for="(v, i) in tests"
        :aria-current="t.index === i ? 'step' : undefined"
        :class="{ active: t.index === i }"
        @click="t.index = i"
      >
        <component
          :is="i < t.count ? CheckCircle2 : i === t.fault ? AlertTriangle : Circle"
          :class="i < t.count ? 'good' : i === t.fault ? 'gold' : ''"
        />
        <span>V{{ i }}　{{ v.title }}</span
        ><small>{{ t.stateAt(i) }}</small>
      </button>
    </section>
    <section class="panel stepView" aria-live="polite">
      <div class="line">
        <em>演示 · V{{ t.index }} / {{ t.stateAt(t.index) }}</em
        ><small>S01 / r{{ t.rev }}　{{ t.bRoute }}</small>
      </div>
      <h2>{{ t.current.ask }}</h2>
      <p>{{ t.current.needs }}</p>
      <div :class="t.index === t.fault ? 'alert' : 'hint'">
        {{
          t.index < t.count
            ? t.current.proof
            : t.index === t.fault
              ? t.reason
              : t.index > t.count
                ? '仅查看要求。请先完成 V' + t.count + '，后续结果不计入进度。'
                : '等待核对本步虚构证据。'
        }}
      </div>
      <Pairs v-if="[4, 6].includes(t.index)" />
      <div class="row" v-if="t.index === 7" v-for="r in t.rollback">
        {{ r.label }}<strong>{{ r.status }}</strong>
      </div>
      <details>
        <summary>展开依据及恢复位置</summary>
        <p>
          {{ t.index < t.count ? '回执 SIM-R' + t.rev + '-V' + t.index : '缺少完整回执' }} ·
          {{ t.count ? '上次确认 V' + (t.count - 1) : '尚无通过项' }}。{{
            t.current.needs
          }}。未核实的结果不可用于下游。
        </p>
      </details>
      <p v-if="t.index < t.count">
        {{ t.count === 8 ? '本轮演练结束' : '本步已完成，可定位 V' + t.count + ' 继续。' }}
      </p>
      <div class="actions">
        <RouterLink v-for="i in t.current.pages" :to="paths[i - 1]" @click="visit(i)"
          >查看{{ labels[i - 1] }} ›</RouterLink
        ><RouterLink to="/handoff">释放与交接 ›</RouterLink>
      </div>
      <p v-if="lock || t.fault === 0">{{ lock || '请选择逐步演练或阻塞示例，跳页不会执行操作。' }}</p>
      <div class="actions">
        <button v-if="t.fault > 0 && t.index === t.fault" :disabled="!!lock" @click="t.repair">
          模拟补齐条件
        </button>
        <button
          v-else
          class="primary"
          :disabled="!!lock || t.index !== t.count || t.fault >= 0"
          @click="t.advance"
        >
          演练当前步骤<ArrowRight />
        </button>
        <button @click="t.revise" :disabled="!!lock">修订演示输入</button>
      </div>
    </section>
  </div>
  <section v-if="t.history.length" class="panel">
    <h3>修订历史 · 不计入本轮</h3>
    <p v-for="h in t.history">{{ h }}</p>
  </section>
</template>
