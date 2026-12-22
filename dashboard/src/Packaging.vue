<script setup lang="ts">
import { useDesk } from './store';
import { useTrial } from './trial';
const d = useDesk(),
  t = useTrial();
function changeRoute(s: string) {
  if (t.bRoute !== s) {
    t.bRoute = s;
    t.revise();
  }
}
</script>
<template>
  <div class="grid split">
    <section class="panel">
      <div class="tabs">
        <button
          v-for="v in ['简化 B', '完整 B']"
          :disabled="!!d.unavailable || d.occupied || d.pendingOp"
          @click="changeRoute(v)"
          :class="{ active: t.bRoute === v }"
        >
          {{ v }}
        </button>
      </div>
      <p>
        改变路线将修订输入，原演示结果留档失效。{{
          d.limit || (d.occupied ? '占用未释放，只读' : '原包 O 只读，禁止原地改写。')
        }}
      </p>
      <h2>{{ t.bRoute }} · 同源重建</h2>
      <div class="row">合并<strong>RadixArk BF16 QSA 副本 · 仅 N1 合入增量</strong></div>
      <div class="row">
        路由专家<strong>{{
          t.bRoute === '简化 B' ? '复用 NVFP4 专家及尺度' : 'BF16 专家重新量化'
        }}</strong>
      </div>
      <div class="row">
        校准<strong>{{ t.bRoute === '简化 B' ? '不适用' : '独立专家校准 · 校准集 K04' }}</strong>
      </div>
      <div class="row">编码<strong>重新编码受影响投影，独立重建整包</strong></div>
      <p>保留同源副本，校验失败回到最近已核步骤，不沿用失败分片。{{ t.summary }}</p>
    </section>
    <section class="panel">
      <h3>加载与实推回执</h3>
      <template v-for="i in [3, 6]"
        ><h3>{{ i === 3 ? 'N0 · 无增量' : 'N1 · 含增量' }}</h3>
        <p>
          {{
            t.count > i || (t.fault === 6 && i === 6)
              ? '构建、加载与同输入实推均有演示回执'
              : t.fault === i
                ? '打包完成 · 加载待验证 · 实推待核'
                : '构建、加载与实推待核'
          }}
        </p></template
      >
      <RouterLink to="/validation">查看步骤与恢复位置 ›</RouterLink>
    </section>
  </div>
</template>
