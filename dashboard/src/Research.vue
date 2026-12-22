<script setup lang="ts">
import { ref, computed } from 'vue';
import { useRoute } from 'vue-router';
import { useDesk } from './store';
import Relations from './Relations.vue';
const route = useRoute(),
  d = useDesk(),
  gap = ref(false),
  idx = ref(0),
  period = ref(1),
  category = ref('全部'),
  confirm = ref(false),
  group = ref('全部');
const id = Number(route.meta.id);
const topics =
  '人格核心 思维方式 价值观 情绪与反应 情感与依赖 人际关系 兴趣与喜好 自主性与意愿 缺点与矛盾 人格发展 语言及交流 证据与反例'.split(
    ' ',
  );
const entries = [
  [
    'E041',
    '3.3',
    'B 本人行为',
    '修复员把两张不同日期的标签放在一起，随后将展示牌翻到了背面。',
    '修复员',
    '暂缓摆放',
    '两张标签的日期不同',
    '可以先摆放，也可以等待核验',
    '翻转展示牌',
    '对照材料可能改变行动',
    '也可能只为清理架面',
  ],
  [
    'E042',
    '3.4',
    'D 旁人视角',
    '访客认为，修复员是为了避免把日期写错。',
    '访客',
    '解释行为',
    '访客没有参与登记',
    '可以询问或自行解释',
    '访客作出推测',
    '不能归为修复员本人的动机',
    '访客可能误解现场安排',
  ],
  [
    'E043',
    '3.5',
    'A 本人认识',
    '修复员在备忘里写道，“今天我按旧目录先展出，校对后再改。”',
    '修复员',
    '相反的次序',
    '展览临近开场',
    '延期或附注展出',
    '先行展出',
    '紧急时也允许有条件地先行动',
    '不能推广为一律先核验',
  ],
  [
    'E044',
    '4.1',
    'F 归属待核',
    '一张没有落款的纸条贴在抽屉上。',
    '未知',
    '归属缺失',
    '记录不完整',
    '无法判断',
    '无法确认',
    '缺归属，退回待核',
    '作者可能是另一位工作人员',
  ],
];
const loc = computed(() => d.volume + '.' + d.chapter);
const found = computed(() => entries.findIndex((e) => e[1] === loc.value));
const e = computed(() => entries[d.sourceId]);
const chapters = computed(() =>
  Array.from({ length: 10 }, (_, i) => i + 1).filter(
    (n) => !gap.value || !d.readIds.includes(d.volume + '.' + n),
  ),
);
const filtered = computed(() =>
  entries.filter((v) => category.value === '全部' || v[2][0] === category.value),
);
const candidates = computed(() =>
  entries.filter((v, i) => group.value === '全部' || (group.value === '待核' ? i === 3 : i !== 3)),
);
function locate() {
  [d.volume, d.chapter] = e.value[1].split('.').map(Number);
}
function reread() {
  if (!d.readIds.includes(loc.value)) d.readIds.push(loc.value);
  d.record('补读预览 · ' + loc.value + '，定位已去重');
  gap.value = false;
}
function withdraw() {
  if (d.unavailable) return;
  d.withdrawn = true;
  confirm.value = false;
  d.record('展览来源组已撤回，D03 与关联候选已失效');
}
</script>
<template>
  <section v-if="d.withdrawn" class="panel">
    <h2>展览来源组已撤回</h2>
    <p>
      已隐藏关联材料。E041–044 → P02 → 家族 G04 → D03 / D04 → T04 →
      v0.3。已停止后续使用，权重影响仍待核查。
    </p>
    <RouterLink to="/datasets">查看受影响版本</RouterLink>
  </section>
  <div v-else-if="id === 2" class="grid reading">
    <section class="panel">
      <h3>阅读目录</h3>
      <select v-model="d.volume" aria-label="卷册" @change="d.chapter = 1">
        <option v-for="n in 17" :value="n">第 {{ n }} 册 / 共 17 册</option>
      </select>
      <label class="choice"><input type="checkbox" v-model="gap" />仅显示缺口</label>
      <button
        class="entry"
        v-for="n in chapters"
        :class="{ active: n === d.chapter }"
        @click="d.chapter = n"
      >
        第 {{ n }} 章 <small>{{ d.readIds.includes(d.volume + '.' + n) ? '已遍历' : '待补读' }}</small>
      </button>
    </section>
    <article class="paper" :class="{ night: !d.book }" :style="{ fontSize: d.font + 'px' }">
      <div class="line">
        第 {{ d.volume }} 册 / 第 {{ d.chapter }} 章
        <button @click="d.book = !d.book">{{ d.book ? '深色' : '纸张' }}</button>
      </div>
      <label>字号 {{ d.font }} <input type="range" min="15" max="22" v-model.number="d.font" /></label>
      <h2>展厅里的旧目录</h2>
      <small>虚构定位 {{ loc }} · 片段 01 · r1</small>
      <div v-if="found >= 0">
        玻璃柜的后面，留着一小块没有贴标签的空位。<br /><br /><mark>{{ entries[found][3] }}</mark
        ><br /><br />闭馆铃声响起时，长桌上摊开的目录仍停在同一页。
      </div>
      <div v-else>该位置仅演示目录与覆盖状态，没有正文材料。</div>
      <div class="line">
        <button :disabled="d.chapter === 1" @click="d.chapter--">上一章</button>{{ d.chapter }} /
        10<button :disabled="d.chapter === 10" @click="d.chapter++">下一章</button>
      </div>
    </article>
    <section class="panel">
      <h3>片段检查</h3>
      <p v-if="loc === '3.3' || loc === '3.4'">
        跨段场景 S04 · 3.3 → 3.4 · {{ d.readIds.includes('3.4') ? '两段已遍历' : '后段待补读' }}
      </p>
      <button
        v-if="loc === '3.3'"
        @click="
          d.chapter = 4;
          gap = false;
        "
      >
        续接下一段
      </button>
      <p>
        已遍历无发现 {{ d.readIds.filter((x) => !entries.some((e) => e[1] === x)).length }} 处 · 未覆盖
        {{ 170 - d.readIds.length }} 处
      </p>
      <div class="row">
        已遍历定位 <strong>{{ d.readIds.length }} / 170</strong>
      </div>
      <div class="row">已提取 <strong>3</strong></div>
      <div class="row">已复核 <strong>1</strong></div>
      <p>17 册各 10 个演示定位，按唯一编号统计。补读不增加提取或审核数。</p>
      <div class="hint">
        {{ d.readIds.includes(loc) ? '该位置已遍历' : '缺口 · 未收到完整输出' }}
        <p>{{ found >= 0 ? entries[found][2] : '暂无归属' }}</p>
      </div>
      <div class="stack">
        <button :disabled="!!d.unavailable" @click="reread">模拟补读当前片段</button>
        <button
          v-if="found >= 0"
          @click="
            d.sourceId = found;
            $router.push('/extraction');
          "
        >
          查看对应提取
        </button>
        <p v-else>没有可定位的提取项</p>
      </div>
    </section>
  </div>
  <div v-else-if="id === 3" class="grid leftRail">
    <section class="panel">
      <h3>候选场景</h3>
      <select
        v-model="group"
        aria-label="归属筛选"
        @change="d.sourceId = entries.indexOf(candidates[0])"
      >
        <option>全部</option>
        <option>已知</option>
        <option>待核</option>
      </select>
      <button
        class="entry"
        v-for="v in candidates"
        :class="{ active: e === v }"
        @click="d.sourceId = entries.indexOf(v)"
      >
        {{ v[5] }}<small>{{ v[0] }} · {{ v[2] }}</small>
      </button>
      <div class="hint">观察、解释与心理推测分列。缺少行为主体时暂停采用。</div>
    </section>
    <section class="panel">
      <div class="line">
        <h2>{{ e[5] }}</h2>
        <em>{{ e[2] }}</em>
      </div>
      <div class="row" v-for="(label, i) in ['处境', '可选行动', '可观察行为']">
        {{ label }}<strong>{{ e[i + 6] }}</strong>
      </div>
      <div class="row">情绪与后果 <span>未明确，不推断</span></div>
      <div class="alert">有限归纳 · {{ e[9] }}</div>
      <div class="row">
        说话人 / 主体<strong>{{ e[4] }}</strong>
      </div>
      <p>
        价值冲突 ·
        {{ d.sourceId === 0 ? '及时展示与准确性之间的权衡，动机待核' : '证据不足，不据此推定动机' }}
      </p>
      <p>
        条件变化后的备选反应 ·
        {{
          d.sourceId === 0 ? '若临近开场，可能附注展示' : '若补齐署名，可重新核对归属'
        }}。假设不算经历。
      </p>
      <p>其他解释 · {{ e[10] }}</p>
      <div class="actions">
        <RouterLink to="/evidence">查看依据</RouterLink
        ><button
          @click="
            d.sourceId = 2;
            $router.push('/evidence');
          "
        >
          查看反例</button
        ><RouterLink to="/review">{{ d.sourceId === 3 ? '退回待核' : '前往审核' }}</RouterLink>
      </div>
    </section>
  </div>
  <div v-else-if="id === 4" class="grid leftRail">
    <section class="panel">
      <h3>人格目录</h3>
      <button
        v-for="(t, i) in topics"
        class="entry"
        :class="{ active: i === period }"
        @click="period = i"
      >
        P{{ String(i + 1).padStart(2, '0') }}　{{ t }}
      </button>
    </section>
    <div>
      <section class="panel">
        <div class="line">
          <h3>P{{ String(period + 1).padStart(2, '0') }} / {{ topics[period] }}</h3>
          <em>{{ period === 1 ? '有限归纳' : '暂无归纳' }}</em>
        </div>
        <p v-if="period !== 1">该维度尚未收录虚构资料。选择“思维方式”可查看时间线。</p>
        <template v-else
          ><h2>{{ idx === 0 ? '材料不符时，可能先暂停。' : '允许附注疑点后先行展示。' }}</h2>
          <p>
            适用条件 · {{ idx === 0 ? '筹备期，时间充足' : '临近开场，仍可补正' }}　尚不确定 · 私人动机
          </p>
          <div class="actions">
            <em>人格归纳 · 有限</em><span>原作事实未接入</span><span>现实适配待核</span
            ><span>Rel 设定无关联</span>
          </div></template
        >
      </section>
      <div class="grid" v-if="period === 1">
        <section class="panel">
          <h3>判断的变化</h3>
          <button
            class="entry"
            v-for="(t, i) in ['筹备期 · r1', '开场前 · r2']"
            :class="{ active: idx === i }"
            @click="idx = i"
          >
            {{ t }}
          </button>
          <div class="row">旧结论 r1<strong>筹备期 · 可暂停</strong></div>
          <div class="row">例外 r2<strong>开场前 · 可附注展出</strong></div>
          <p>修订理由 · 出现相反安排，限缩适用范围。保留原结论。</p>
          <button
            @click="
              d.sourceId = idx ? 2 : 0;
              $router.push('/evidence');
            "
          >
            定位正反证据
          </button>
        </section>
        <section class="panel">
          <h3>关联主题</h3>
          <Relations
            :period="idx"
            @choose="
              (v) => {
                d.sourceId = v;
                $router.push('/evidence');
              }
            "
          />
        </section>
      </div>
    </div>
  </div>
  <template v-else
    ><section class="panel">
      <div class="line">
        <h3>证据索引</h3>
        <select
          v-model="category"
          aria-label="证据类别"
          @change="filtered.length && (d.sourceId = entries.indexOf(filtered[0]))"
        >
          <option v-for="v in ['全部', 'A', 'B', 'C', 'D', 'E', 'F']">{{ v }}</option>
        </select>
      </div>
      <p>A 本人认识 · B 本人行为 · C 有限归纳 · D 旁人看法 · E 心理推测 · F 归属不明或冲突</p>
      <button
        v-for="v in filtered"
        class="entry"
        :class="{ active: e === v }"
        @click="d.sourceId = entries.indexOf(v)"
      >
        <strong>{{ v[0] }}</strong>第 {{ v[1] }} 节 <span>{{ v[5] }}</span><span>{{ v[2] }}</span>
      </button>
    </section>
    <p v-if="!filtered.length" class="panel">该类别暂无记录，请重新筛选。</p>
    <div v-else class="grid split">
      <section class="panel">
        <h3>证据核对 · {{ e[0] }}</h3>
        <div class="paper brief" :class="{ night: !d.book }">{{ e[3] }}</div>
        <p>视角 · {{ e[4] }}　{{ e[2] }}　来源 r1 · R1 未接入</p>
        <p>限缩条件 · {{ e[10] }}</p>
        <div class="actions">
          <button
            @click="
              locate();
              $router.push('/reading');
            "
          >
            查看原位置</button
          ><RouterLink to="/profile">返回档案</RouterLink><RouterLink to="/review">进入审核</RouterLink>
        </div>
      </section>
      <section class="panel">
        <h3>使用范围</h3>
        <p>
          定位 {{ e[1] }} → {{ e[0] }} ·
          {{
            d.sourceId === 3
              ? '归属待核，禁止采用'
              : d.sourceId === 1
                ? '旁人推测，仅供对照'
                : d.sourceId === 2
                  ? '反例，限缩适用条件'
                  : '观察依据'
          }}。来源整组撤回影响 D04 与 T04。
        </p>
        <p>展览来源组 · 关联 P02、家族 G04、冻结版 D03、候选 v0.3。</p>
        <button @click="confirm = true" :disabled="!!d.unavailable">预览来源撤回</button>
        <div class="alert" v-if="confirm">
          撤回将使全组资料、版本与派生候选失效。旧记录留存，重置演示可还原。
          <div class="actions">
            <button @click="confirm = false">取消</button><button @click="withdraw">确认演示撤回</button>
          </div>
        </div>
      </section>
    </div></template
  >
</template>
