<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, watch } from 'vue';
import * as ec from 'echarts/core';
import { GraphChart } from 'echarts/charts';
import { CanvasRenderer } from 'echarts/renderers';
ec.use([GraphChart, CanvasRenderer]);
const props = defineProps<{ period: number }>(),
  emit = defineEmits<{ choose: [number] }>();
const area = ref<HTMLDivElement>(),
  names = ['核验', '旁人', '反例'];
let plot: ec.ECharts, ro: ResizeObserver;
function render() {
  plot.setOption({
    animation: false,
    series: [
      {
        type: 'graph',
        layout: 'none',
        left: '17%',
        right: '17%',
        top: '21%',
        bottom: '21%',
        symbolSize: 51,
        itemStyle: { color: '#213c35', borderColor: '#d9ba77' },
        label: { show: true, color: '#f2f0e7' },
        data: ['判断', ...names].map((name, i) => ({
          name,
          x: [50, 0, 100, 50][i],
          y: [45, 0, 0, 100][i],
        })),
        links: names.map((_, i) => ({
          source: 0,
          target: i + 1,
          lineStyle: { color: i === props.period * 2 ? '#d9ba77' : '#8ed9e5', width: 2 },
        })),
      },
    ],
  });
}
onMounted(() => {
  plot = ec.init(area.value!);
  render();
  plot.on('click', (e: any) => {
    if (e.dataType === 'edge') emit('choose', e.dataIndex);
    else if (e.dataIndex) emit('choose', e.dataIndex - 1);
  });
  ro = new ResizeObserver(() => {
    if (area.value?.offsetWidth) plot.resize();
  });
  ro.observe(area.value!);
});
watch(() => props.period, render);
onBeforeUnmount(() => {
  ro.disconnect();
  plot.dispose();
});
</script>
<template>
  <div ref="area" style="height: 210px"></div>
  <div class="actions">
    <button v-for="(name, i) in names" class="link" @click="emit('choose', i)">
      {{ name }} · E04{{ i + 1 }}
    </button>
  </div>
</template>
