<script setup lang="ts">
import { useDesk } from './store';
import TaskActions from './TaskActions.vue';
import { ArrowRight, BookMarked } from 'lucide-vue-next';
const d = useDesk();
</script>
<template>
  <section class="panel bench">
    <div class="line">
      <h2><BookMarked /> T04 / 尝试 {{ d.attempt }}　{{ d.status }}</h2>
      <strong class="gold">控制 v{{ d.controlVersion }} · {{ d.controller }}</strong>
    </div>
    <div class="line">
      <span>本地任务服务 · {{ d.stale ? '状态未知' : '演示在线' }}</span
      ><span>Codex · {{ d.connected ? '演示在线' : '协作离线' }} / 额度未知</span
      ><span>心跳 · {{ d.heartbeat }}</span
      ><span>最迟让行 · {{ d.stale ? '未知' : d.expired ? '已到期' : '20:30' }}</span>
    </div>
    <p v-if="d.limit || d.phase === '请求未确认'" class="alert">
      {{ d.limit || '让行请求送达未知，请核对原记录，禁止重发' }}
    </p>
  </section>
  <div class="grid split custody">
    <div class="flow">
      <section class="panel">
        <div class="line">
          <h3>任务与断点</h3>
          <RouterLink to="/monitor">查看监控 ›</RouterLink>
        </div>
        <div class="row">
          进程 / 显存 / 文件锁<strong>{{ d.releaseText }}</strong>
        </div>
        <div class="row">
          最近完整点<strong>{{ d.position }}</strong>
        </div>
        <template v-if="d.nowStep"
          ><div class="row">
            当前进度<strong>第 {{ d.nowStep }} 步 · 未存 {{ d.nowStep - d.fullStep }} 步</strong>
          </div>
          <div class="segments track">
            <span class="done" :style="{ width: (100 * d.fullStep) / d.nowStep + '%' }"></span
            ><span class="issue"></span></div
        ></template>
        <p v-else>当前步未上报，没有可用的恢复位置。</p>
        <p>
          暂停保存后仍可能占用显存。保存退出须等完整写入。立即让行优先释放，舍弃未存进度。取消只终止本次尝试。
        </p>
        <TaskActions />
      </section>
      <section class="panel">
        <div class="line">
          <h3>操作回执</h3>
          <em>{{ d.opLabel }}</em>
        </div>
        <template v-if="d.operation"
          ><p>
            {{ d.opKind === '打包' ? '候选包 B04' : 'T04' }} · {{ d.opActor }} · 提交于 19:42 · 预期控制
            v{{ d.opVersion }} · {{ d.pendingOp ? '受理未知' : '原操作记录' }}
          </p>
          <div class="actions" v-if="d.pendingOp">
            <label
              >模拟原回执
              <select aria-label="模拟原回执" v-model="d.opChoice">
                <option v-for="s in ['仍未知', '成功', '失败']">{{ s }}</option>
              </select></label
            ><button :disabled="d.stale" @click="d.reconcile">查看原回执</button>
          </div></template
        >
        <p v-else>没有待核对的操作。结果未知时只查原操作号，禁止重发。</p>
      </section>
    </div>
    <div class="flow">
      <section class="panel">
        <h3>现在能做</h3>
        <p>
          {{
            d.stale
              ? '仅可查看最后记录'
              : d.owner === 'Codex 协作' && !d.connected
                ? '协作中断，本地任务仍按原授权运行。接管不会重启任务。'
                : '仅处理已授权范围，恢复协作不会自动移交控制。'
          }}
        </p>
        <p v-if="d.connected && d.owner !== 'Codex 协作'" class="gold">
          可查看交接差异。确认前保持当前控制人。
        </p>
        <div class="stack">
          <button
            v-if="['全部接管', '接管训练'].includes(d.owner)"
            @click="d.modal = '本人接管'"
            :disabled="!!d.unavailable || d.scene === '权限过期'"
          >
            选择接管范围
          </button>
          <RouterLink to="/review" @click="d.filter = '全部'"
            >查看待审 {{ d.pending.length }} · 争议 {{ d.disputed }} <ArrowRight
          /></RouterLink>
          <button :disabled="!!d.unavailable" @click="d.swapCollaboration">
            {{ d.connected ? '模拟协作离线' : '模拟协作恢复' }}
          </button>
          <button
            :class="{ primary: d.connected && d.owner !== 'Codex 协作' && !d.canRecover }"
            @click="d.modal = '交接摘要'"
          >
            预览脱敏交接摘要
          </button>
        </div>
      </section>
      <section class="panel">
        <h3>需要等待</h3>
        <p>
          {{
            d.limit ||
            d.trainGate ||
            (d.phase === '释放待核' ? '缺少资源释放凭据' : '真实 ML01、ML02 未验收')
          }}
        </p>
        <RouterLink
          v-if="d.independentMissing"
          to="/review"
          @click="
            d.filter = '待独立审核';
            d.selected = d.queue.findIndex((q) => !q.independent);
          "
          >查看缺首判的组 ›</RouterLink
        >
        <p>
          缺独立判断
          {{ d.independentMissing }} 项。本人意见不补签。已提交的判断及回执未知的操作禁止重跑。
        </p>
        <RouterLink to="/settings">查看授权与资源策略 ›</RouterLink>
      </section>
    </div>
  </div>
</template>
