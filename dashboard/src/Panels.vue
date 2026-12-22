<script setup lang="ts">
import { useDesk } from './store';
import { useRouter } from 'vue-router';
import { ref } from 'vue';
const compared = ref(false);
const d = useDesk(),
  router = useRouter();
function go(path: string) {
  d.modal = '';
  router.push(path);
}
</script>
<template>
  <h3>T04 · {{ d.status }}</h3>
  <p class="alert" v-if="d.actionGate">{{ d.actionGate }}</p>
  <p>控制 v{{ d.controlVersion }} · 当前控制人　{{ d.controller }}</p>
  <p>最近完整检查点　{{ d.checkpoint }}</p>
  <template v-if="d.modal === '立即让行'">
    <p>请求 {{ d.operation }} · 19:42</p>
    <div class="alert" v-if="d.phase === '请求未确认'">
      未确认请求是否送达。请核对记录，禁止自动重发。
    </div>
    <template v-else
      ><p>停止派发，优先释放本中心资源。{{ d.checkpoint }} 后的未提交进度将舍弃。</p>
      <div class="row" v-for="(r, i) in ['自有进程退出', '显存释放', '文件锁释放']">
        {{ r }}<strong>{{ d.released[i] ? '已确认' : '待核实' }}</strong>
      </div>
    </template>
    <button v-if="d.phase === '正在让行'" class="primary" @click="d.verify">核对释放回执</button>
    <p v-if="d.phase === '释放待核'" class="alert">
      缺少{{
        d.released[0] ? (d.released[1] ? '文件锁' : '显存') : '自有进程'
      }}回执，停止重试。保持等待。
    </p>
    <button @click="go('/monitor')">查看训练监控</button>
  </template>
  <template v-else-if="['暂停', '保存并退出', '取消尝试'].includes(d.modal)">
    <p>{{ d.position }} · 当前第 {{ d.nowStep }} 步</p>
    <div class="alert">
      {{
        d.modal === '暂停'
          ? '保存后暂留显存，尚未让行。'
          : d.modal === '保存并退出'
            ? '完整保存后退出并核对释放，写入失败则保留旧断点。'
            : '仅取消本次尝试，舍弃 ' + (d.nowStep - d.fullStep) + ' 步，不删除历史。'
      }}
    </div>
    <button class="primary" :disabled="!!(d.actionGate || d.trainGate)" @click="d.confirmAction">
      {{ d.modal === '暂停' ? '确认演示暂停' : '确认' + d.modal }}
    </button>
  </template>
  <template v-else-if="d.modal === '申请恢复'">
    <p>{{ d.position }} · 新尝试 {{ d.attempt + 1 }} · 重新核查释放记录</p>
    <div
      v-for="v in [
        '控制权与授权',
        '独占时段与资源余量',
        '冻结集 ' + d.taskData + ' 与基座',
        '运行环境与配置',
        '优化器、调度器与随机状态',
        '数据顺序与断点完整性',
      ]"
      class="row"
    >
      {{ v }}<span>{{ d.trainGate ? '待核' : '演示符合' }}</span>
    </div>
    <p>
      将从 {{ d.taskData }} / {{ d.checkpoint }} 继续 T04，重新占用本中心资源。需要退出时请立即让行。
    </p>
    <p>{{ d.trainGate }}</p>
    <button class="primary" :disabled="!!(d.trainGate || d.actionGate)" @click="d.resume">
      确认演示恢复
    </button>
  </template>
  <template v-else-if="d.modal === '交接摘要'">
    <p>内存预览 · 已脱敏 · 不会发送 · 刷新不保留</p>
    <div
      class="row"
      v-for="(value, key) in {
        阶段: '研究审核 / 训练演练',
        最近输出: d.position,
        控制版本: 'v' + d.controlVersion,
        回执: d.opLabel,
        存档: d.saveStatus,
        释放: d.releaseText,
        下一步: d.pendingOp ? '核对原操作' : d.canRecover ? '核对恢复条件' : '核对待审队列',
        本人操作: d.controller,
        个人修改: d.queue.filter((q) => q.decision).length + ' 项裁决 · ' + d.disputed + ' 项争议',
        冻结集: d.withdrawn ? '已撤回' : d.frozen ? 'D03、D04' : 'D03',
        任务数据: d.taskData,
        模型候选: 'Victorique ' + d.version,
        失败或限制: d.limit || d.phase,
        禁重跑: '已提交的判断、回执未知的操作',
      }"
    >
      {{ key }}<strong>{{ value }}</strong>
    </div>
    <h3>审核与本人修订</h3>
    <p v-for="q in d.queue">
      {{ q.title }} · r{{ q.rev }} · {{ q.decision || (q.locked ? '等待本人' : '待独立审核') }}
    </p>
    <template v-if="d.connected && d.owner !== 'Codex 协作'">
      <button v-if="!compared" @click="compared = true">查看交接差异</button>
      <template v-else
        ><p>
          控制权将由 {{ d.controller }} 转至 Codex 协作，任务与本人修订保留。{{
            d.pendingOp ? '原操作结果待核，暂不可交还' : ''
          }}
        </p>
        <p v-for="q in d.queue">
          {{ q.title }} · {{ q.history.length }} 条本地变更 ·
          {{ q.independent ? '独立判断已锁定' : '缺独立判断' }}
        </p>
        <button :disabled="!!d.actionGate || d.pendingOp" @click="d.handBack">
          确认交还协作
        </button></template
      ></template
    >
    <p v-else>{{ d.connected ? '已交还' : '协作离线，保留当前控制人' }}</p>
  </template>
  <template v-else>
    <p>本地任务服务 · {{ d.stale ? '未知' : '演示在线' }}　Qwen4 · 未连接</p>
    <p>Codex · {{ d.connected ? '演示可用' : '离线' }}　额度未知</p>
    <p>
      已登记 {{ d.queue.filter((q) => q.locked).length }} 项首判或意见 · 缺独立判断
      {{ d.independentMissing }} 项
    </p>
    <p>待处理 {{ d.pending.length }} 项 · {{ d.limit || '独占时段 19:00–20:30' }}</p>
    <p>接管仅变更控制人，原任务保持当前状态。授权、时段与资源限制仍然有效。可在交接摘要中交还。</p>
    <label v-for="v in ['接管审核', '接管训练', '全部接管']" class="choice"
      ><input type="radio" v-model="d.scope" :value="v" />{{ v }}</label
    >
    <p class="gold">{{ d.unavailable }}</p>
    <p>{{ d.position }} · {{ d.opLabel }} · {{ d.releaseText }}</p>
    <button class="primary" :disabled="!!d.actionGate || d.scene === '权限过期'" @click="d.takeover">
      确认接管
    </button>
    <button :disabled="!!d.actionGate" @click="d.controlVersion++">模拟控制版本变化</button
    ><button @click="go('/review')">审核队列</button><button @click="go('/monitor')">训练监控</button>
  </template>
</template>
