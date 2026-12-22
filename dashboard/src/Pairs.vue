<script setup lang="ts">
import { useTrial } from './trial';
const t = useTrial();
</script>
<template>
  <div class="scroll" tabindex="0" aria-label="演示配对比较表">
    <table class="pair">
      <caption>
        配对报告 · 演示 / 每组 12 对
      </caption>
      <thead>
        <tr>
          <th v-for="v in ['对照', '错转对', '对转错', '未变', '缺失', '净收益']">{{ v }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="p in t.pairs">
          <th>
            {{ p.name }}<small>{{ p.use }}</small>
          </th>
          <td v-for="(n, i) in p.values" :data-label="['错转对', '对转错', '未变', '缺失'][i]">
            {{ n }}
          </td>
          <td data-label="净收益">{{ p.values[3] ? '无法归因' : p.values[0] - p.values[1] }}</td>
        </tr>
      </tbody>
    </table>
  </div>
  <p>
    {{
      t.fault === 6
        ? '训练端净增 4，交付端净减 1，出现 2 项退化。'
        : t.fault === 4
          ? t.reason
          : '对转错单列为退化，缺少有效对照时不推算收益。'
    }}以上均为虚构记录。
  </p>
</template>
