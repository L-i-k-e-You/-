<script setup lang="ts">
import { computed, ref } from 'vue';
import { useDesk } from './store';
const d = useDesk(),
  q = computed(() => d.current),
  action = ref('保留争议');
const filters = ['全部', '需要本人', '待独立审核', '保留争议'];
function list(f: string) {
  return d.queue.filter(
    (v) =>
      f === '全部' ||
      (f === '需要本人'
        ? d.pending.includes(v)
        : f === '待独立审核'
          ? !v.independent
          : v.decision === f),
  );
}
const rows = computed(() => list(d.filter));
const actions = ['本人确认', '修订后确认', '退回补读', '降为假设', '限缩范围', '保留争议'];
</script>
<template>
  <div class="grid audit">
    <section class="panel">
      <h3>审核队列</h3>
      <select
        aria-label="筛选审核"
        :value="d.filter"
        @change="
          d.filter = ($event.target as HTMLSelectElement).value;
          if (rows.length) d.selected = d.queue.indexOf(rows[0]);
        "
      >
        <option v-for="v in filters" :value="v">{{ v }} · {{ list(v).length }}</option>
      </select>
      <button
        class="entry"
        v-for="v in rows"
        :class="{ active: v === q }"
        @click="d.selected = d.queue.indexOf(v)"
      >
        {{ v === d.queue[0] ? 'G06 · 归属' : 'G07 · 用途' }}<br />{{ v.title
        }}<small>r{{ v.rev }} · {{ v.decision || (v.locked ? '等待本人' : '待独立审核') }}</small>
      </button>
      <button v-if="!rows.length" @click="d.filter = '全部'">清除筛选</button>
      <p>两组均影响下游使用 · 可用 0 · 待本人 {{ d.pending.length }}</p>
      <p>自动检查 · 结构完整</p>
      <p>反向复核 · 待复核</p>
      <p>缺独立判断 {{ d.independentMissing }} / 2 · 争议隔离 {{ d.disputed }} 组</p>
      <p>误收与反例遗漏 · 尚无独立对照，两项分母未知，不计算比例。</p>
      <div class="hint">独立判断提交后才展示候选意见。本人裁决单独记录。</div>
    </section>
    <template v-if="rows.length">
      <section class="panel">
        <div class="line">
          <h3>来源材料</h3>
          <button @click="d.book = !d.book">{{ d.book ? '深色' : '纸张' }}</button>
        </div>
        <div class="paper" :class="{ night: !d.book }" :style="{ fontSize: d.font + 'px' }">
          <small>虚构片段 · 展览筹备期 · 记录完整</small>{{ q.source }}
        </div>
        <label>字号 {{ d.font }} <input type="range" min="15" max="22" v-model.number="d.font" /></label>
        <RouterLink to="/evidence">返回证据索引</RouterLink>
        <h3 class="gold">待答问题</h3>
        <p>{{ q.question }}</p>
        <template v-if="q.locked"
          ><div class="hint">
            <h3>候选意见 · {{ d.selected ? '范围过宽' : '归属冲突' }}</h3>
            {{
              d.selected
                ? '可复制展览材料。反例为借阅单没有勾选复制权限。'
                : '当事人明确表示需要核实。反例为旁注由记录员所写。'
            }}
          </div></template
        >
      </section>
      <section class="panel">
        <h3>{{ q.locked ? '本人裁决' : d.eligible ? '我的独立判断' : '本人意见' }}</h3>
        <template v-if="!q.locked">
          <p>
            {{
              d.eligible
                ? '虚构审核员 · 具备本组首判资格'
                : '知情复核 · 已知候选或参与拟稿，仅记录本人意见，不能独立签署。'
            }}
          </p>
          <button v-if="d.eligible" class="link" @click="q.informed = true">模拟已知候选</button>
          <label class="choice" v-for="v in q.options"
            ><input type="radio" v-model="q.pick" :value="v" />{{ v }}</label
          >
          <label
            >判断依据、反例与不确定项<textarea
              v-model="q.reason"
              placeholder="仅填写虚构说明"
            ></textarea>
          </label>
          <div v-if="q.base !== q.rev" class="alert">
            该条目已被更新，草稿已保留。r1 → r2，新增材料完整性标记。<button
              @click="
                q.base = q.rev;
                q.pick = '';
              "
            >
              核对差异后重新判断
            </button>
          </div>
          <p>{{ d.unavailable || '选择判断并填写理由，提交后锁定本次判断。' }}</p>
          <button
            class="primary"
            :disabled="!d.eligible || !!d.unavailable || !q.pick || !q.reason.trim() || q.rev !== q.base"
            @click="d.submit()"
          >
            提交独立判断
          </button>
          <template v-if="!d.eligible"
            ><p>{{ d.reviewGate }}</p>
            <button v-if="d.reviewGate" @click="d.modal = '本人接管'">本人接管</button
            ><button
              :disabled="!!d.reviewGate || !q.pick || !q.reason.trim() || q.rev !== q.base"
              @click="d.submit(true)"
            >
              记录本人意见
            </button></template
          >
        </template>
        <template v-else
          ><p>{{ q.independent ? '首判已锁定' : '本人意见 · 仍缺独立判断' }} · 争议和未核组保持隔离。</p>
          <p v-for="h in q.history">{{ h }}</p>
          <select v-model="action" aria-label="裁决方式">
            <option v-for="a in actions">{{ a }}</option>
          </select>
          <textarea
            v-model="q.comment"
            placeholder="填写本次裁决理由或修订内容"
            aria-label="裁决理由"
          ></textarea>
          <p>
            {{ d.reviewGate || '填写理由以保存。'
            }}{{ action.includes('确认') ? '记录本人决定，独立审核状态另计。' : '暂不进入可用清单。' }}
          </p>
          <button
            :disabled="!!d.reviewGate || !q.comment.trim()"
            @click="d.decide(action)"
            class="primary"
          >
            保存本人裁决</button
          ><button v-if="d.reviewGate" @click="d.modal = '本人接管'">本人接管</button
          ><button
            @click="
              d.selected = 1 - d.selected;
              d.filter = '全部';
            "
          >
            下一项
          </button></template
        >
      </section></template
    >
    <section v-else class="panel">当前筛选无结果</section>
  </div>
</template>
