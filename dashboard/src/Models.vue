<script setup lang="ts">
import { computed, ref } from 'vue';
import { useDesk } from './store';
import { useRoute, useRouter } from 'vue-router';
import { useTrial } from './trial';
import Pairs from './Pairs.vue';
import { watch } from 'vue';
import Packaging from './Packaging.vue';
const t = useTrial(),
  expected = ref(0),
  legacy = ref(false);
const d = useDesk(),
  router = useRouter(),
  page = Number(useRoute().meta.id);
const advanced = ref(false),
  rank = ref(8),
  profile = ref('验证配置'),
  resume = ref('完整检查点 CP-600'),
  confirm = ref(false);
const source = ref(d.taskData);
if (d.savedStep) resume.value = '完整检查点 CP-' + d.savedStep;
else if (source.value === 'D04') resume.value = '完整检查点 CP-300';
watch(
  () => d.savedStep,
  (step) => {
    if (step && source.value === d.taskData) {
      resume.value = '完整检查点 CP-' + step;
      confirm.value = false;
    }
  },
);
watch([() => t.technical, profile, rank, source], () => {
  confirm.value = false;
});
watch(
  () => t.technical,
  () => {
    resume.value = '新任务 · 不沿用旧断点';
  },
);
function pickSource() {
  resume.value = source.value === 'D04' ? '新任务 · 不沿用旧断点' : '完整检查点 CP-600';
  confirm.value = false;
}
const usable = computed(() => d.scene === '训练预检' && profile.value === '验证配置');
const checks = computed(() => ({
  数据版本: d.withdrawn
    ? '来源已失效'
    : source.value === 'D04' && !d.frozen
      ? '未冻结'
      : source.value + ' 已冻结',
  独占时段: d.limit || '19:00–20:30',
  工具链能力: usable.value ? '演示通过' : '未验证',
  操作权限: d.trainGate || '演示通过',
  检查点:
    (d.savedStep && resume.value === '完整检查点 CP-' + d.savedStep && source.value !== d.taskData) ||
    (resume.value.includes('CP-600') && source.value === 'D04') ||
    (resume.value.includes('CP-300') && source.value !== 'D04')
      ? '跨版本断点不可用'
      : d.scene === '断点缺失' || resume.value.includes('缺失')
        ? '缺失优化器'
        : rank.value !== 8 || d.scene === '断点不兼容'
          ? '配置不兼容'
          : '兼容',
  资源与退出: d.occupied
    ? '资源未释放'
    : d.scene === '时段不足'
      ? '退出时间不足'
      : usable.value
        ? '演示通过'
        : '未核实',
}));
const gate = computed(
  () =>
    d.trainGate ||
    (!usable.value
      ? '训练工具链未验证'
      : d.occupied
        ? '资源未释放'
        : d.session || d.other
          ? '存在体验会话'
          : source.value === 'D04' && !d.frozen
            ? '尚未冻结'
            : checks.value.检查点 !== '兼容'
              ? checks.value.检查点
              : ''),
);
function start() {
  if (gate.value || d.session || t.technical || expected.value !== d.controlVersion || !confirm.value)
    return;
  d.receipt('启动', '已受理');
  d.taskData = source.value;
  d.phase = '训练中';
  d.scene = '训练中';
  d.record(
    source.value === 'D04' ? 'D04 新任务 · 已载入第 360 步演示快照' : '预检完成 · 已载入 D03 演示快照',
  );
  confirm.value = false;
  router.push('/monitor');
}
const step = ref(3),
  stages = ['输入校验', '权重合并', '校准', 'NVFP4 量化', 'Basalt 打包', '加载验证'];
const steps = [
  '基座与分词器匹配',
  '合并产物 M04 已保留',
  '独立校准清单 K04',
  '输出分片未通过完整性校验',
  '未执行，不能视为已打包',
  '尚未验证加载或回退',
];
const choice = ref(''),
  locked = ref(false),
  original = ref(true),
  pair = ref(0);
const pairs = [
  'A / B · 档案',
  'A / C · 权重',
  'B / D · 权重',
  'C / D · 档案',
  'D / E · 合并、量化与部署的综合差异',
];
const versions = ['v0.4', 'v0.3', 'v0.2', '原始基线'],
  selected = ref(1);
const model = computed(() => versions[selected.value]);
const invalid = computed(() => !selected.value || (d.withdrawn && selected.value === 1));
const versionGate = computed(
  () =>
    d.unavailable ||
    (d.pendingOp ? '原操作结果待核' : d.isTechnical ? '技术验证包不可选为人格候选' : '') ||
    (d.session
      ? '请先结束当前体验'
      : d.occupied
        ? '资源未释放'
        : invalid.value
          ? '版本失效或加载未通过'
          : selected.value !== 1
            ? '已是基线或无下一回退点'
            : ''),
);
</script>
<template>
  <section class="panel" v-if="d.operation && [9, 11, 13].includes(page)">
    <div class="line">
      <strong>{{ d.opLabel }}</strong
      ><RouterLink to="/handoff">核对原操作 ›</RouterLink>
    </div>
    <p v-if="d.pendingOp">结果未知，禁止重复启动或打包。</p>
  </section>
  <template v-if="page === 9">
    <div class="tabs">
      <button :class="{ active: !t.technical }" @click="t.technical = false">人格训练</button
      ><button :class="{ active: t.technical }" @click="t.technical = true">合成技术验证</button>
    </div>
    <div class="grid split" v-if="t.technical">
      <section class="panel">
        <h2>实验性 · 同源 GGUF / QSA LoRA / rank 16</h2>
        <label
          >合成清单
          <select aria-label="合成清单">
            <option>S01 / r{{ t.rev }}</option>
          </select></label
        >
        <p>
          Unsloth · 仅合成，禁止人格资料与跨用途断点。{{
            t.count > 5 ? '技术存档 TC-40 · 下一批 41' : '尚无完整技术断点'
          }}
        </p>
        <details>
          <summary>核对模板与时段预算</summary>
          <div
            class="row"
            v-for="(v, k) in {
              标准LoRA: 'rank 16 / alpha 16',
              目标: 'QSA 十层 Q/K/V/O，门控冻结',
              输入: '微批 1 · 累积 4 · 512 token',
              预算: '独占时段 19:00–20:30 · 退出预留 2 分钟',
              资源: '显存、系统提交量、磁盘待实测',
            }"
          >
            {{ k }}<strong>{{ v }}</strong>
          </div>
        </details>
      </section>
      <section class="panel">
        <h3>技术预检</h3>
        <p>{{ t.summary }} · {{ d.limit || '仅可在验证中心逐步演练' }}</p>
        <p>真实工具链和资源未验证，ML02 不授权人格训练。</p>
        <RouterLink to="/validation">查看技术验证步骤 ›</RouterLink>
      </section>
    </div>
    <div v-else class="grid split">
      <section class="panel">
        <div class="line">
          <h2>训练配置</h2>
          <button @click="advanced = !advanced">{{ advanced ? '简单模式' : '高级模式' }}</button>
        </div>
        <div class="stack">
          <label
            >基础模型<select disabled>
              <option>Qwen4 · 同源训练权重未验证</option>
            </select></label
          >
          <label
            >数据版本<select aria-label="训练数据版本" v-model="source" @change="pickSource">
              <option value="D03">D03 · {{ d.withdrawn ? '失效' : '演示冻结集' }}</option>
              <option value="D04" :disabled="!d.frozen || d.withdrawn">
                D04 · {{ d.withdrawn ? '失效' : d.frozen ? '已冻结' : '待冻结' }}
              </option>
            </select></label
          >
          <label
            >训练模板<select v-model="profile">
              <option>验证配置</option>
              <option>实验性配置</option>
            </select></label
          >
          <label
            >恢复位置<select aria-label="恢复位置" v-model="resume" @change="confirm = false">
              <option v-if="d.savedStep">完整检查点 CP-{{ d.savedStep }}</option>
              <option v-if="d.frozen && d.taskData === 'D04'">完整检查点 CP-300</option>
              <option>新任务 · 不沿用旧断点</option>
              <option>完整检查点 CP-600</option>
              <option>缺失优化器 CP-720</option>
            </select></label
          >
          <label v-if="advanced"
            >LoRA Rank · 演示默认 8，变更将不兼容<select v-model.number="rank">
              <option>8</option>
              <option>16</option>
            </select></label
          >
        </div>
        <div v-if="!d.frozen" class="hint">
          D04 待冻结。<RouterLink to="/datasets">核对数据版本</RouterLink>
        </div>
        <p>真实训练能力未验证，推理包不能据此直接训练。演练成功分支请选择“训练预检”并接管训练。</p>
      </section>
      <section class="panel">
        <h3>启动前检查</h3>
        <div class="row" v-for="(v, k) in checks">
          {{ k }}<strong>{{ v }}</strong>
        </div>
        <p>真实操作始终关闭。{{ gate || '本次仅演示控制流程。' }}</p>
        <button
          :disabled="!!gate"
          class="primary"
          @click="
            expected = d.controlVersion;
            confirm = true;
          "
        >
          演示启动预览
        </button>
        <div class="alert" v-if="confirm">
          T04 / {{ source }} / {{ resume }} · Rank {{ rank }}。继续将模拟占用设备，可让行退出。
          <button @click="confirm = false">取消</button
          ><span v-if="expected !== d.controlVersion">控制版本已变化，重新预览。</span
          ><button :disabled="!!gate || expected !== d.controlVersion" @click="start">
            确认模拟启动
          </button>
        </div>
      </section>
    </div> </template
  ><template v-else-if="page === 11">
    <section class="panel">
      <div class="line">
        <h3>成包路线 · S01 / r{{ t.rev }}</h3>
        <button @click="legacy = !legacy">{{ legacy ? '返回技术路线' : '查看历史失败 · v0.4' }}</button>
      </div>
    </section>
    <Packaging v-if="!legacy" /><template v-else>
      <section class="panel">
        <h3>转换流程 · v0.4</h3>
        <div class="tabs">
          <button v-for="(s, i) in stages" :class="{ active: step === i }" @click="step = i">
            {{ i + 1 }}　{{ s }}　{{ i < 3 ? '已完成' : i === 3 ? '失败' : '未执行' }}
          </button>
        </div>
      </section>
      <div class="grid split">
        <section class="panel">
          <h2>{{ stages[step] }}</h2>
          <div :class="step === 3 ? 'alert' : 'hint'">{{ steps[step] }}</div>
          <div class="row">输入 <strong>D03 / CP-600 / M04</strong></div>
          <div class="row">
            输出 <strong>{{ step < 3 ? '中间产物保留' : '候选包不可用' }}</strong>
          </div>
          <p>只允许在来源有效并重新核验工具链后从量化步骤重做，失败分片不可复用。</p>
        </section>
        <section class="panel">
          <h3>版本保护</h3>
          <p>原始基线保留。候选 v0.4 禁止启用，加载状态未验证。</p>
          <RouterLink to="/versions">查看版本状态</RouterLink>
        </section>
      </div>
    </template> </template
  ><template v-else-if="page === 12">
    <div class="tabs">
      <button @click="t.showPair = false" :class="{ active: !t.showPair }">人格盲比</button
      ><button @click="t.showPair = true" :class="{ active: t.showPair }">技术验证</button>
    </div>
    <section v-if="t.showPair" class="panel">
      <h2>训练与交付 · {{ t.summary }}</h2>
      <p>G0 关闭 / G1 开启适配器。N0 无增量 / N1 含增量。原包 O 用于对照构建差异。</p>
      <Pairs />
    </section>
    <template v-else>
      <section class="panel">
        <div class="line">
          <h3>匿名比较 · 哪份说明保留了判断边界？</h3>
          <button @click="original = !original">{{ original ? '查看显示稿' : '查看首次原答' }}</button>
        </div>
        <p>
          虚构场景 · 两份清单的日期不同，应怎样记录？　{{ original ? '首次原答' : '最终显示稿' }} ·
          条件固定，耗时未测
        </p>
      </section>
      <div class="grid">
        <section class="panel" v-for="(v, i) in ['甲', '乙']">
          <h2>方案{{ v }}</h2>
          <p>
            {{ i ? '保留两个日期，等来源核对后再定。' : '直接沿用后一个日期。'
            }}{{ original ? '附有演示处理标记。' : '' }}
          </p>
          <label class="choice"
            ><input type="radio" v-model="choice" :disabled="locked" :value="v" />选择方案{{ v }}</label
          >
        </section>
      </div>
      <section class="panel">
        <label class="choice"
          ><input type="radio" v-model="choice" value="相当" :disabled="locked" />两者相当</label
        >
        <button
          v-if="!locked"
          class="primary"
          :disabled="!choice || !!d.unavailable"
          @click="locked = true"
        >
          锁定判断并揭示版本
        </button>
        <template v-else
          ><h3>已锁定 · {{ choice }}</h3>
          <p>甲 / 乙　{{ pairs[pair] }}　外部记忆与采样相同。首次原答与显示稿的处理差异单列。</p>
          <p>
            A 原权重与旧档案，B 更换档案，C 更换权重，D 更换两项，E 为最终 NVFP4 专属模型与新档案。D/E
            如更换引擎，只记录综合差异。检索和裁剪另查。人格判断、自然度、通用能力及性能均未实测。
          </p>
          <button
            @click="
              pair = (pair + 1) % pairs.length;
              locked = false;
              choice = '';
              original = true;
            "
          >
            下一组盲比
          </button></template
        >
      </section>
    </template> </template
  ><template v-else>
    <section class="panel">
      <h3>模型版本 · 仅影响训练中心</h3>
      <button
        class="entry"
        v-for="(v, i) in versions"
        :class="{ active: selected === i }"
        @click="
          selected = i;
          confirm = false;
        "
      >
        <strong>{{ v }}</strong> {{ i < 2 ? 'D03' : 'D01' }}
        <span>{{
          i === 0 ? '量化失败' : d.withdrawn && i === 1 ? '已失效' : i === 1 ? '演示候选' : '可用基线'
        }}</span>
      </button>
    </section>
    <div class="grid split">
      <section class="panel">
        <h2>版本来源　{{ model }}</h2>
        <div class="hint">
          {{ selected < 2 ? 'D03 → P02 r2 → CP-600 → M04' : '独立基线 D01' }} →
          {{ invalid ? '验证未通过' : '演示验证通过' }}
        </div>
        <p>体验版本 · {{ d.version }}。不提供切换 Rel 的操作。</p>
      </section>
      <section class="panel">
        <h3>回退预览</h3>
        <p>{{ versionGate || '从 v0.3 返回 v0.2，保留原候选。仅改变体验选择，不改正式运行环境。' }}</p>
        <button :disabled="!!versionGate" @click="confirm = true">查看回退影响</button>
        <div class="alert" v-if="confirm">
          仅影响训练中心。回退后需重新核对体验资格，可在工作台改回。<button @click="confirm = false">
            取消</button
          ><button
            :disabled="!!versionGate"
            @click="
              d.choose('v0.2');
              d.record('演示回退至 v0.2');
              confirm = false;
            "
          >
            确认演示回退
          </button>
        </div>
      </section>
    </div>
    <section class="panel">
      <div class="line">
        <h3>原包 O · {{ t.count === 8 ? '演示回退已核' : '回退待核' }}</h3>
        <RouterLink to="/validation">查看演示回执 ›</RouterLink>
      </div>
      <p>N0 / N1 · 仅技术验证，不可体验。独立于人格候选和体验版本切换。</p>
      <div class="row" v-for="r in t.rollback">
        {{ r.label }}<strong>{{ r.status }}</strong>
      </div>
    </section>
  </template>
</template>
