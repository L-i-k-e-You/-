<script setup lang="ts">
import { ref, computed } from 'vue';
import { useDesk } from './store';
import { useRoute } from 'vue-router';
import { useTrial } from './trial';
const t = useTrial();
const d = useDesk(),
  page = useRoute().meta.id,
  pick = ref(0),
  confirm = ref(false);
const groups = [
  ['G04', '标签核验', '有限归纳 · 改变时限，观察判断差异', '已审核'],
  ['G05', '修订次序', '与 G04 同源，改写不能跨集', '近重复'],
  ['G06', '转述归属', '旁人观点误归为本人，拒绝采用', '归属错误'],
  ['G07', '资料使用', '来源权限未核实，保留待审', '尚未审核'],
];
const risk = ['同源跨集', '权限不明', '评估隔离未确认', '检查通过'];
const reasons = [
  'G04 与 G05 跨训练、验证划分，须成组隔离',
  '材料权限缺失，禁止加入清单',
  '未收到独立评估隔离结果',
  '仅纳入已审核 G04，排除 3 个风险组',
];
const active = computed(() => groups[pick.value]);
const gate = computed(() => d.datasetGate || (d.frozen ? '该版本已冻结' : ''));
function freeze() {
  if (gate.value) return;
  d.frozen = true;
  confirm.value = false;
  d.record('已模拟冻结 D04');
}
</script>
<template>
  <template v-if="page === 7">
    <section class="panel metrics">
      <div v-for="(v, i) in ['情境家族', '已审核', '需复核', '已排除']">
        {{ v }}
        <h2>{{ d.withdrawn ? '停用' : [4, 1, 1, 2][i] }}</h2>
      </div>
    </section>
    <div class="grid split">
      <section class="panel">
        <h3>候选概览 · 虚构元数据</h3>
        <button v-for="(g, i) in groups" :class="{ active: i === pick }" class="entry" @click="pick = i">
          {{ g[0] }}　{{ d.withdrawn ? '材料已隐藏' : g[1] }}
          <em>{{ d.withdrawn ? '已撤回' : g[3] }}</em>
        </button>
        <p>演示仅显示候选差异，不包含语料或可训练回答。</p>
      </section>
      <section class="panel">
        <h3>审核详情 · {{ active[0] }}</h3>
        <p v-if="!d.withdrawn">
          {{ pick < 2 ? '同源族 A · 同组划分' : '受限组 · 独立隔离' }} ·
          {{
            pick === 2
              ? '错误认领经历'
              : pick === 1
                ? '可能复现台词、评估材料同源'
                : pick === 3
                  ? '私有信息权限不明'
                  : '仅保留已核验组'
          }}
        </p>
        <details v-if="!d.withdrawn" :key="pick">
          <summary>查看变体与划分依据</summary>
          <p>来源 E041 → P02 → {{ active[0] }} → 变体甲 / 乙</p>
          <div class="row">
            判断差异 <strong>{{ active[2] }}</strong>
          </div>
          <div class="row">
            背诵 / 隐私 / 虚构经历 <span>{{ pick ? '待核验' : '演示未发现' }}</span>
          </div>
        </details>
        <div class="alert">
          {{ pick || d.withdrawn ? '禁止进入可用清单' : '可纳入冻结预览，仍需检查同源隔离' }}
        </div>
        <RouterLink to="/evidence">回查来源</RouterLink
        ><RouterLink to="/datasets">查看数据版本</RouterLink>
      </section>
    </div></template
  >
  <template v-else
    ><div class="tabs">
      <button
        :class="{ active: !d.techList }"
        @click="
          d.techList = false;
          confirm = false;
        "
      >
        人格训练</button
      ><button
        :class="{ active: d.techList }"
        @click="
          d.techList = true;
          confirm = false;
        "
      >
        合成技术验证
      </button>
    </div>
    <section v-if="d.techList" class="panel">
      <h2>S01 / r{{ t.rev }} · 仅合成验证</h2>
      <p>与人格冻结集互斥，不迁入真实材料、争议组或人格断点。</p>
      <RouterLink to="/validation">查看验证步骤 ›</RouterLink>
    </section>
    <div v-else class="grid leftRail">
      <section class="panel">
        <h3>数据版本</h3>
        <button
          class="entry"
          v-for="v in ['D04', 'D03', 'D02']"
          :class="{ active: d.dataset === v }"
          @click="
            d.dataset = v;
            confirm = false;
          "
        >
          {{ v }}
          <small>{{
            d.withdrawn || v === 'D02' ? '已失效' : v === 'D04' && !d.frozen ? '待冻结' : '已冻结'
          }}</small>
        </button>
      </section>
      <section class="panel">
        <h2>{{ d.dataset }} / 版本清单</h2>
        <p>
          合成清单不参与划分。G06 / G07 单独隔离，争议 {{ d.disputed }} 组、缺独立首判
          {{ d.independentMissing }} 组，均不随 G04 冻结。
        </p>
        <div v-if="d.withdrawn || d.dataset === 'D02'" class="alert">
          来源已撤回或失效。阻断继续使用，旧版留档。受影响范围 · G04 → D03 / D04 → T04 →
          v0.3。可回退至独立基线 v0.2，已训练权重仍需核查。
        </div>
        <template v-else-if="d.dataset === 'D04' && !d.frozen">
          <p>对比 D03 · 新增 1 组，剔除 2 组，未审 1 组。仅 G04 进入本次预览。</p>
          <label
            >隔离演练
            <select v-model="d.risk" aria-label="隔离演练" @change="confirm = false">
              <option v-for="v in risk">{{ v }}</option>
            </select></label
          >
          <div v-for="(v, i) in ['同源情境家族', '授权范围', '独立评估隔离']" class="row">
            {{ v }}<strong>{{ d.risk === risk[i] ? d.risk : '演示通过' }}</strong>
          </div>
          <div class="alert">{{ reasons[risk.indexOf(d.risk)] }}</div>
          <button class="primary" :disabled="!!gate" @click="confirm = true">冻结版本预览</button>
          <div class="hint" v-if="confirm">
            D04 将锁定为只读清单。后续变化需要新版本，重置演示可还原。
            <div class="actions">
              <button @click="confirm = false">取消</button><button @click="freeze">确认模拟冻结</button>
            </div>
          </div>
        </template>
        <div class="hint" v-else>
          已冻结 · 版本只读。来源组 r1 / G04，校验范围为虚构标识。未访问封存内容。
        </div>
        <div class="actions">
          <RouterLink to="/samples">候选差异</RouterLink
          ><RouterLink to="/evidence">来源与撤回</RouterLink>
        </div>
      </section>
    </div></template
  >
</template>
