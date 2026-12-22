<script setup lang="ts">
import { useDesk } from './store';
const d = useDesk();
</script>
<template>
  <p class="gold">{{ d.trainGate || '仅演示 · 操作前核对控制权与断点' }}</p>
  <div class="actions">
    <button
      v-if="!['全部接管', '接管训练'].includes(d.owner)"
      class="primary"
      :disabled="!!d.unavailable || d.scene === '权限过期'"
      @click="d.modal = '本人接管'"
    >
      本人接管
    </button>
    <button v-if="d.canRecover" class="primary" :disabled="!!d.trainGate" @click="d.modal = '申请恢复'">
      申请恢复
    </button>
    <button v-if="d.phase === '训练中'" :disabled="!!d.trainGate" @click="d.modal = '暂停'">
      保存并暂停
    </button>
    <template v-if="['训练中', '已暂停'].includes(d.phase)">
      <button :disabled="!!d.trainGate" @click="d.modal = '保存并退出'">保存并退出</button>
      <button :disabled="!!d.trainGate" @click="d.modal = '取消尝试'">取消本次尝试</button>
    </template>
    <button class="yield" v-if="d.canYield" @click="d.yieldNow">立即让行</button>
    <button v-if="d.request" @click="d.modal = '立即让行'">查看释放记录</button>
  </div>
  <p v-if="d.lost">舍弃未提交进度 {{ d.lost }} 步。恢复仅使用完整点。</p>
  <p v-if="d.saveStatus !== '未请求保存'" :class="{ alert: d.saveStatus.includes('失败') }">
    {{ d.saveStatus }}
  </p>
</template>
