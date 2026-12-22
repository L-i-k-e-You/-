<script setup lang="ts">
import { useDesk } from './store';
const d = useDesk();
</script>
<template>
  <div class="grid split">
    <section class="panel">
      <h2>运行控制</h2>
      <div
        class="row"
        v-for="(v, k) in {
          当前控制人: d.controller,
          控制版本: 'v' + d.controlVersion,
          任务: 'T04 / ' + d.attempt + ' · ' + d.position,
          心跳: d.heartbeat,
          释放: d.releaseText,
          本地任务服务: d.stale ? '未知' : '演示在线',
          'Qwen4 推理': '未连接',
          'Codex 协作': d.connected ? '演示在线' : '离线',
          剩余额度: '未知',
        }"
      >
        {{ k }}<strong>{{ v }}</strong>
      </div>
      <button :disabled="!!d.unavailable" @click="d.swapCollaboration">
        {{ d.connected ? '模拟协作离线' : '模拟协作恢复' }}
      </button>
      <RouterLink to="/handoff">自主推进与交接中心 ›</RouterLink>
      <h3>高负载任务</h3>
      <div class="row">第六阶段优先 <strong>始终开启</strong></div>
      <div class="row">资源不明或时段不足 <strong>禁止启动</strong></div>
      <div class="row">并行任务上限 <strong>1 个重任务</strong></div>
      <div class="alert">演示无法更改系统设置，不能授权真实任务。协作恢复后需查看摘要并显式交还。</div>
    </section>
    <section class="panel">
      <h2>本人接管</h2>
      <p class="gold">协作离线时，仍可管理获准的工作。</p>
      <div class="row">
        未完成审核 <strong>{{ d.pending.length }} 项</strong>
      </div>
      <div class="row">
        最近完整断点 <strong>{{ d.checkpoint }}</strong>
      </div>
      <p>{{ d.limit || '演示时段 19:00–20:30' }} · {{ d.status }}</p>
      <div class="stack">
        <button class="primary" @click="d.modal = '本人接管'">选择接管范围</button
        ><button @click="$router.push('/review')">查看本人审核队列</button
        ><button @click="$router.push('/monitor')">查看训练监控</button
        ><button @click="d.modal = '交接摘要'">预览脱敏交接摘要</button>
      </div>
    </section>
  </div>
</template>
