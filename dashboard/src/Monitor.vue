<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch, nextTick, onActivated } from 'vue';
import TaskActions from './TaskActions.vue';
import { useDesk } from './store';
import { series, type Point } from './stream';
import * as ec from 'echarts/core';
import { LineChart } from 'echarts/charts';
import { TooltipComponent, GridComponent, LegendComponent, DataZoomComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
ec.use([LineChart, TooltipComponent, LegendComponent, GridComponent, DataZoomComponent, CanvasRenderer]);
const d = useDesk(),
  chart = ref<HTMLDivElement>(),
  tab = ref(0),
  pos = ref(1),
  table = ref(false);
const saved = computed(() => d.fullStep),
  data = computed(() => series(d.scene === '事件缺口', d.nowStep));
const exists = computed(() => d.checkpoint !== '无');
const fields: [keyof Point, string][][] = [
  [
    ['loss', '训练损失'],
    ['val', '验证损失'],
  ],
  [['rate', '学习率']],
  [['speed', '速度 · 词元/秒']],
  [['vram', '显存 · GB']],
];
let plot: ec.ECharts, ro: ResizeObserver;
function draw() {
  if (!chart.value || !exists.value) return;
  if (!plot) {
    plot = ec.init(chart.value);
    ro = new ResizeObserver(() => {
      if (chart.value?.offsetWidth) plot.resize();
    });
    ro.observe(chart.value);
    plot.on('updateAxisPointer', (e: any) => {
      if (e.axesInfo?.length) pos.value = Number(e.axesInfo[0].value) + 1;
    });
  }
  const x = data.value;
  plot.setOption(
    {
      animation: false,
      color: ['#8ed9e5', '#d9ba77'],
      tooltip: { trigger: 'axis', confine: true },
      legend: { top: 0, textStyle: { color: '#f2f0e7' } },
      grid: { top: 40, bottom: 62, left: 65, right: 22 },
      dataZoom: [
        { type: 'inside' },
        { type: 'slider', height: 18, bottom: 4, textStyle: { color: '#b3c4be' } },
      ],
      xAxis: { type: 'category', data: x.map((_, i) => (i + 1) * 10), axisLabel: { color: '#b3c4be' } },
      yAxis: {
        type: 'value',
        scale: true,
        splitLine: { lineStyle: { color: '#354d48', type: 'dashed' } },
        axisLabel: { color: '#b3c4be' },
      },
      series: fields[tab.value].map(([key, name], i) => ({
        name,
        type: 'line',
        data: x.map((p) => (p ? p[key] : null)),
        showSymbol: false,
        lineStyle: { type: i ? 'dashed' : 'solid' },
      })),
    },
    true,
  );
}
function point(i: number) {
  pos.value = i;
  plot?.dispatchAction({ type: 'showTip', seriesIndex: 0, dataIndex: i - 1 });
}
watch([tab, data], () => {
  pos.value = 1;
  nextTick(draw);
});
onMounted(draw);
onActivated(() => plot?.resize());
onBeforeUnmount(() => {
  ro?.disconnect();
  plot?.dispose();
});
</script>
<template>
  <section class="panel metrics">
    <div
      v-for="(v, k) in {
        '任务 / 尝试': 'T04 / ' + d.attempt,
        训练步数: exists ? data.length * 10 + ' / 1200' : '未上报',
        Epoch: exists ? '1 / 2' : '未知',
        最近完整断点: d.checkpoint,
      }"
    >
      {{ k }}
      <h2>{{ v }}</h2>
    </div>
  </section>
  <div class="grid split monitor">
    <section class="panel">
      <div class="line">
        <h3>训练趋势</h3>
        <button class="link" @click="table = !table">{{ table ? '曲线' : '数据表' }}</button>
      </div>
      <template v-if="exists">
        <div class="tabs">
          <button
            v-for="(v, i) in ['损失', '学习率', '速度', '显存']"
            :class="{ active: i === tab }"
            @click="tab = i"
          >
            {{ v }}
          </button>
        </div>
      </template>
      <div ref="chart" class="chart" v-show="!table && exists"></div>
      <div v-if="exists && table" class="scroll">
        <table>
          <thead>
            <tr>
              <th>步数</th>
              <th v-for="[, name] in fields[tab]">{{ name }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(p, i) in data">
              <td>{{ 10 * (i + 1) }}</td>
              <td v-for="[key] in fields[tab]">{{ p ? p[key] : '事件缺失' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <template v-if="exists"
        ><div class="actions">
          <label
            >第 {{ pos * 10 }} 步
            <input
              type="range"
              aria-label="步数"
              min="1"
              :max="data.length"
              :value="pos"
              @input="point(+($event.target as HTMLInputElement).value)"
          /></label>
          <span v-for="[key, name] in fields[tab]">
            {{ name }} {{ data[pos - 1]?.[key] ?? '事件缺失' }}
          </span>
          <button class="link" @click="draw">重置缩放</button>
        </div>
      </template>
      <p v-else>没有可用的监控曲线。选择“训练中”可查看演示数据。</p>
    </section>
    <section class="panel">
      <h3>任务状态 · {{ d.taskData }}</h3>
      <h2>{{ d.status }}</h2>
      <p>{{ d.limit || '独占时段 19:00–20:30 · 预计退出 2 分钟' }}</p>
      <p v-if="d.phase === '已失败'" class="alert">任务已停止。降低批量并重新验证资源后再申请恢复。</p>
      <RouterLink to="/review" v-if="d.phase.includes('待审核')">查看待审核事项</RouterLink>
      <p v-if="exists" class="gold">若此刻退出，最多丢失 {{ d.nowStep - d.fullStep }} 步。</p>
      <p>普通暂停保存断点，可能仍占显存。立即让行优先退出本中心任务。</p>
      <TaskActions />
      <p>{{ d.releaseText }} · {{ d.heartbeat }}</p>
      <RouterLink to="/handoff">断点与交接 ›</RouterLink>
    </section>
  </div>
  <section class="panel">
    <template v-if="exists"
      ><h3>学习与存档 · {{ d.position }} · 未存 {{ d.nowStep - d.fullStep }} 步</h3>
      <p>
        有效回复 96 token · 梯度 {{ d.scene === '非有限值' ? '非有限值' : '有限' }} · 目标参数{{
          d.scene === '零更新' ? '零更新' : d.scene === '非有限值' ? '不可判定' : '有更新'
        }}
        · 非目标冻结。损失下降不代表学会。
      </p>
      <p>
        系统提交量 21 / 40 GB · 磁盘余量 18 GB · 预计退出 2 分钟 ·
        {{ d.scene === '断点缺失' ? '优化器状态缺失，禁止续用' : '适配器冷载与完整续训分别核查' }}
      </p></template
    >
    <h3>任务事件 · 与曲线联动</h3>
    <p v-if="!exists">尚未收到训练事件</p>
    <template v-else>
      <button class="entry" @click="point(saved / 10)">
        19:30　第 {{ saved }} 步　完整检查点已保存
      </button>
      <button v-if="d.scene === '事件缺口'" class="entry" @click="point(33)">
        19:03　第 330 步　事件缺失，保留断点
      </button>
      <button class="entry" @click="point(d.taskData === 'D04' ? 16 : 32)">
        19:02　第 {{ d.taskData === 'D04' ? 160 : 320 }} 步　显存上升
      </button></template
    >
  </section>
</template>
