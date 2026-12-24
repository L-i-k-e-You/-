<script setup lang="ts">
import { computed } from 'vue';
import { ClipboardList } from 'lucide-vue-next';
import type { Dossier, Plan } from './technical';

const props = defineProps<{ id: number; d: Dossier; plan: Plan }>();
const p = computed(() => props.d.draft);
const r = computed(() => p.value.rubric);
const t = computed(() => p.value.training);
const b = computed(() => p.value.budget);
const title: Record<number, string> = {
  1: '预案进度',
  9: '实验设计与来源',
  10: '预算与停止条件',
  11: '转换前提',
  12: '首答对照判据',
  13: '来源版本登记',
  14: '权限与工具环境',
  18: 'V0、V1 证据缺口',
  19: '预案交接',
};
const entries: Record<string, string> = {
  gguf: 'GGUF 清单',
  nvfp4: 'NVFP4 清单',
  mergeCopy: '合并区副本',
  drafter: '草稿组件',
  builds: 'N0 与 N1 估算',
  original: 'O 副本估算',
  temporary: '临时预留',
  failure: '失败保留',
  reserve: '系统与项目余量',
};
const gb = (bytes: number) => (bytes / 1e9).toFixed(2) + ' GB';
const gib = (bytes: number) => (bytes / 2 ** 30).toFixed(2) + ' GiB';
</script>
<template>
  <section class="panel section tech d2" data-testid="dossier">
    <div class="line">
      <h2><ClipboardList /> D2 · {{ title[id] }}</h2>
      <small>预案 r{{ plan.revision }} · {{ plan.digest?.slice(0, 12) }} · 只读，未冻结</small>
    </div>
    <template v-if="[1, 18, 19].includes(id)">
      <div class="tech-facts">
        <div><small>V0 设计</small><strong>待核定</strong></div>
        <div><small>V1 主干</small><strong class="gold">同源待证</strong></div>
        <div><small>真实 ID 与掩码</small><strong>未观测</strong></div>
        <div>
          <small>同卷估算缺口</small><strong>{{ gb(d.disk.gap) }}</strong>
        </div>
      </div>
      <p v-if="id === 1">{{ p.scope }}</p>
      <template v-if="id === 18">
        <p>V0 待处理　{{ d.missing.V0.join('、') }}。</p>
        <p>V1 待处理　{{ d.missing.V1.join('、') }}。</p>
        <details>
          <summary>查看预案与核查依据的 SHA-256</summary>
          <p>整组 {{ plan.digest }}</p>
          <p v-for="(hash, file) in d.evidence" :key="file">{{ file }}<br />{{ hash }}</p>
        </details>
      </template>
      <p v-if="id === 19">
        仅交接预案。无独占时段、执行许可或技术断点。先核对主干转换记录与预算，禁止自动开工。
      </p>
    </template>
    <template v-if="[9, 12].includes(id)">
      <div class="tech-facts">
        <div>
          <small>拟定规则题</small><strong>{{ r.families }} 族 × {{ r.conditions }} 题</strong>
        </div>
        <div>
          <small>未知 / 无关</small><strong>{{ r.unknown }} / {{ r.unrelated }} 题</strong>
        </div>
        <div>
          <small>两端各自净增</small><strong>至少 {{ r.minNet }} 题</strong>
        </div>
        <div>
          <small>N 端保留比</small><strong>至少 {{ r.minRetentionPercent }}%</strong>
        </div>
      </div>
      <p>
        拟每端每版 {{ d.counts.total }} 题，每题 {{ r.repeats }} 次。主规则基线超过
        {{ d.counts.maxBaseline }}/{{ d.counts.ruleCount }} 时，原判据不可达。尚无样本与成绩。
      </p>
      <details :open="id === 12">
        <summary>分区、计分与退化标准</summary>
        <p>{{ p.split }}</p>
        <p v-for="part in p.partitions" :key="part.name">
          <b>{{ part.name }}</b>　{{ part.purpose }}
        </p>
        <p>{{ r.method }}</p>
        <p>{{ r.controls }}</p>
        <p>{{ r.invalid }}</p>
        <p>{{ r.delivery }}</p>
        <p>
          {{ p.decode.mode }} 种子 {{ p.decode.seed }}，最多 {{ p.decode.maxTokens }} token， 单题
          {{ p.decode.timeoutSeconds }} 秒。
        </p>
      </details>
    </template>
    <template v-if="id === 9">
      <details>
        <summary>拟用投影、门控与更新上限</summary>
        <p>
          从 0 编号，第 {{ t.layers.join('、') }} 层，{{ t.projections.join('/') }} 共
          {{ d.counts.targets }} 处。r={{ t.rank }}，α={{ t.alpha }}，dropout={{
            t.dropout
          }}，bias={{ t.bias }}。
        </p>
        <p>{{ t.freeze }}</p>
        <p>
          微批 {{ t.batch }}，累积 {{ t.accumulate }}，最多 {{ t.sequence }} token。
          {{ t.steps }} 次完整更新，合计 {{ d.counts.microBatches }} 个微批，每
          {{ t.saveEvery }} 步保存。 学习率 {{ t.lr }}，种子 {{ t.seed }}。{{ t.optimizer }}
        </p>
        <p>{{ p.tolerance }}</p>
      </details>
      <details>
        <summary>输入 ID 与损失掩码 · 全部未验证</summary>
        <p>{{ p.probes.join('、') }}</p>
        <p>{{ p.alignment }}</p>
      </details>
    </template>
    <template v-if="[9, 11, 13].includes(id)">
      <h3>公开来源快照 · 不代表本机下载状态</h3>
      <p>
        Qwen {{ d.origin.checkpoint.slice(0, 12) }} 仅作参照。RadixArk 同步的
        {{ d.origin.auxiliaryOnly.slice(0, 12) }} 只关联 MTP
        与配套文件。缺两端主干输入修订及转换回执。
      </p>
      <details>
        <summary>为什么同源仍待证</summary>
        <p>
          两份模型卡指向同一模型家族。Qwen 与 RadixArk 的公开文本配置相符。 以下更新过的分片同时列有
          MTP 与其他条目，整片摘要不能说明主干是否相同。
        </p>
        <p>Qwen　{{ d.origin.mixedChanged.join('、') }}</p>
        <p>RadixArk　{{ d.origin.nvMixedChanged.join('、') }}</p>
        <p>
          Unsloth 首片也有 MTP 更新记录。此快照未绑定本机文件；仍缺 GGUF 转换工具修订及两端首次转换的输入依据。
        </p>
      </details>
      <details v-for="s in d.sources" :key="s.repo" :open="id === 13">
        <summary>
          {{ s.repo }} · {{ s.revision.slice(0, 12) }} · {{ s.files.length }} 片 · {{ gb(s.bytes) }}
        </summary>
        <p>{{ s.revision }} · {{ s.license }} · 上游摘要，本机未核</p>
        <details>
          <summary>公开文件名、字节与 SHA-256</summary>
          <p v-for="f in s.files" :key="f.path">
            {{ f.path }} · {{ f.bytes }} B<br />{{ f.sha256 }}
          </p>
          <p>清单附项　{{ s.companions.join('、') }}</p>
        </details>
      </details>
      <p v-if="id !== 9">
        GGUF 仅作资料候选。目标保持 Basalt + Qwen4 NVFP4。 {{ d.drafter.repo }} ·
        {{ d.drafter.revision.slice(0, 12) }} 的适用性待核。无 O 身份与 N0、N1 实物。
      </p>
    </template>
    <template v-if="[9, 10, 14].includes(id)">
      <h3>本机快照 · {{ d.host.at.slice(0, 10) }}</h3>
      <p>
        同卷拟需 {{ gb(d.disk.required) }}，当时可用 {{ gb(d.disk.free) }}，估算差
        <b class="gold">{{ gb(d.disk.gap) }}</b>。无峰值或退出实测，禁止调度。
      </p>
      <details :open="id === 10">
        <summary>预算明细与停止条件</summary>
        <div class="tech-artifacts">
          <span v-for="(value, key) in d.disk.parts" :key="key"
            >{{ entries[key] }}　{{ gb(value) }}</span
          >
        </div>
        <p>{{ b.note }}</p>
        <p>
          拟上限　内存 {{ b.ramGiB }} GiB，显存 {{ b.vramGiB }} GiB，单元 {{ b.unitMinutes }} 分钟，
          总计 {{ b.totalMinutes }} 分钟，另留至少 {{ b.exitMinutes }} 分钟退出。均未授权。
        </p>
        <p>{{ b.stop }}</p>
      </details>
      <details :open="id === 14">
        <summary>本机登记与工具要求</summary>
        <p>
          Windows {{ d.host.os }} · {{ d.host.cpu }} · {{ gib(d.host.ram) }}<br />
          {{ d.host.gpu }} · 注册表 {{ gib(d.host.vram) }} · 驱动 {{ d.host.driver }}
        </p>
        <p>
          控制环境 Python {{ d.host.python }}，候选 Unsloth 要求 ≥3.9 且低于 3.15。 当前环境未登记
          {{
            Object.keys(d.host.packages)
              .filter((k) => !d.host.packages[k])
              .join('、')
          }}。
        </p>
        <p v-for="tool in d.tools" :key="tool.repo">
          {{ tool.repo }} · 公开参考 {{ tool.revision }}
        </p>
        <p>本机训练栈、CUDA 运行库、转换器与 Basalt 版本未核实。未加载工具或模型。</p>
      </details>
      <p v-if="id === 14">
        {{ p.scope }} 自检时段不授权模型操作，未开放安装、下载、GPU、训练、转换和体验。
      </p>
    </template>
    <div class="line">
      <RouterLink v-if="id !== 9" to="/training">查看完整预案</RouterLink>
      <RouterLink v-if="id !== 13" to="/versions">核对公开清单</RouterLink>
      <RouterLink v-if="id !== 14" to="/settings">查看资源与权限</RouterLink>
    </div>
  </section>
</template>
<style scoped>
.d2 {
  overflow-wrap: anywhere;
}
.d2 details {
  padding-block: 5px;
  border-top: 1px solid var(--line);
}
.d2 details[open] > summary {
  margin-bottom: 8px;
}
.d2 h3 {
  margin-top: 14px;
}
.d2 .line:last-child {
  margin: 12px 0 0;
  flex-wrap: wrap;
  gap: 12px;
}
.d2 .tech-artifacts {
  font-size: 13px;
  color: var(--mute);
}
</style>
