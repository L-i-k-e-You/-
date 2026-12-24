<script setup lang="ts">
import { computed, ref } from 'vue';
import { ArrowRight, FileCheck2, ClipboardList } from 'lucide-vue-next';
import { labels, paths } from '../src/pages';
import { clock, label, short, useControl } from './store';
import type { Tech } from './technical';

const props = defineProps<{ id: number; x: Tech }>();
const d = useControl();
const state = computed(() => d.snapshot!);
const task = computed(() => props.x.task);
const fixture = computed(() => props.x.mode === 'fixture');
const formId = ref('');
const pages: Record<number, string[]> = { 9: ['V0', 'V1', 'V4'], 11: ['V2', 'V3', 'V6'] };
const steps = computed(() => props.x.steps.filter((s) => pages[props.id]?.includes(s.stepId)));
const actions = computed(() => props.x.actions.filter((a) => a.page === props.id));
const receipt = computed(() => d.found);
</script>
<template>
  <section v-if="id === 8" class="panel section tech" data-testid="meta">
    <div class="line">
      <h3>技术清单 · 仅元信息</h3>
      <RouterLink to="/validation">查看验证中心 <ArrowRight /></RouterLink>
    </div>
    <span v-if="x.manifest"
      >{{ x.manifest.id }} · r{{ x.revision }} · {{ x.manifest.partitions }} 个分区 ·
      {{ x.manifest.purpose }}</span
    >
    <span v-else>无技术清单。未获准读取、导入或冻结。</span>
    <p v-if="x.plannedPartitions">D2 拟分 {{ x.plannedPartitions }} 区 · 尚无输入版本或条目。</p>
  </section>
  <section v-else class="panel section tech" data-testid="technical">
    <p v-if="x.plan && !x.dossier" class="negative">D2 依据待核，已隐藏预案与来源。仍可查账和让行。</p>
    <template v-if="id === 18 || id === 1">
      <div class="line">
        <h2><ClipboardList /> {{ fixture ? 'D1 虚构实验' : 'ML02 技术验证' }}</h2>
        <em v-if="fixture">虚构通过 {{ x.checked }} / 8 · 不计真实成绩</em>
        <em v-else>{{ x.realExecution ? '已实测 · 总体验收未完成' : '无实验 · 未计分' }}</em>
      </div>
      <div class="tech-facts">
        <div>
          <small>技术结论</small
          ><strong :class="{ negative: x.technicalVerdict.includes('未通过') }">{{
            x.technicalVerdict
          }}</strong>
        </div>
        <div>
          <small>最早受阻</small><strong>{{ x.current || '尚未启动' }}</strong>
        </div>
        <div>
          <small>原包回退</small><strong>{{ x.rollbackState }}</strong>
        </div>
        <div>
          <small>实验资源</small><strong>{{ x.releaseState }}</strong>
        </div>
      </div>
      <p>{{ x.next }}</p>
      <template v-if="id === 18">
        <div class="tech-steps">
          <article
            v-for="s in x.steps"
            :key="s.stepId"
            :data-step="s.stepId"
            :class="{ focusStep: x.current === s.stepId }"
          >
            <div class="line">
              <strong>{{ s.stepId }}　{{ s.title }}</strong>
              <span
                :class="{
                  good: s.state === '通过',
                  negative: s.state === '失败',
                  gold: s.state === '等待证据',
                }"
                >{{ s.state }}</span
              >
            </div>
            <p>
              {{
                s.missingEvidence.length
                  ? '缺 ' + s.missingEvidence.join('、')
                  : s.state === '失败'
                    ? '对照未达到判据'
                    : fixture ? '虚构证据齐备' : '真实回执已核'
              }}
            </p>
            <details v-if="s.evidence.length || s.units.length">
              <summary>查看证据与回执</summary>
              <div v-for="e in s.evidence" :key="e.name" class="evidence">
                {{ e.name }} · {{ e.outcome }} · {{ clock(e.at) }}<br /><small>{{
                  e.evidenceRef
                }}</small>
              </div>
              <div v-if="s.metric">
                {{ s.metric.metricId }} {{ s.metric.value }} {{ s.metric.unit }} /
                {{ s.metric.denominator }} · {{ s.metric.thresholdRef }}
              </div>
              <div v-for="u in s.units" :key="u.taskId">
                {{ u.unitId }} · 尝试 {{ u.attemptId }}<br />任务 {{ u.taskId }}<br />操作
                {{ u.operationId }}
              </div>
            </details>
            <RouterLink :to="paths[s.nextPage - 1]"
              >{{ labels[s.nextPage - 1] }} <ArrowRight
            /></RouterLink>
          </article>
        </div>
        <details class="tech-report">
          <summary>查看本修订报告</summary>
          <p>
            {{ x.technicalVerdict }} · {{ x.rollbackState }} · {{ x.releaseState }} ·
            ML02 整体未验收。{{ x.realExecution ? '已完成步骤的资源与耗时见该步回执。' : '实际资源与耗时未测。' }}
          </p>
          <p v-if="fixture">
            虚构输入 {{ x.inputDigest }}。预置证据标为 seed，不代表有执行任务。只有本修订的回执参与展示。
          </p>
          <p v-for="s in x.steps" :key="s.stepId">
            {{ s.stepId }} · {{ s.state }} ·
            {{ s.evidence.map((e) => e.evidenceRef).join(' / ') || '无证据' }}
          </p>
        </details>
      </template>
      <div class="line">
        <span v-if="task"
          >{{ task.unitId }} · 任务 {{ short(task.taskId) }} · 尝试 {{ task.attemptId }}</span
        >
        <small>最迟让行 {{ clock(x.deadline ?? undefined) }} · ML02 整体未验收</small>
        <RouterLink v-if="id === 1" to="/validation">查看八步 <ArrowRight /></RouterLink>
        <RouterLink to="/handoff">查账与接管 <ArrowRight /></RouterLink>
      </div>
    </template>

    <template v-else-if="id === 11 || id === 9">
      <div class="line">
        <h2>{{ id === 11 ? '构建与对照回执' : '技术配置与训练条件' }}</h2>
        <RouterLink to="/validation">返回验证中心 <ArrowRight /></RouterLink>
      </div>
      <p v-if="id === 11">简化 B 仅为待证路线。构建、加载、实推与释放分别核验。没有发布权限。</p>
      <p v-else>
        无已批准配置。来源、目标投影、原基座冻结、MoE
        路由器、注意力输出门控、掩码和预算均未核定。编号断点不可续训。
      </p>
      <div v-for="s in steps" :key="s.stepId" class="row" :data-step="s.stepId">
        <strong>{{ s.stepId }}　{{ s.title }} · {{ s.state }}</strong>
        <span>{{ s.evidence.map((e) => e.name + ' · ' + e.outcome).join(' / ') || '无回执' }}</span>
        <small v-if="s.missingEvidence.length">缺 {{ s.missingEvidence.join('、') }}</small>
      </div>
      <p v-if="fixture">{{ x.next }}　输入 {{ short(x.inputDigest!) }}</p>
      <div v-if="id === 11" class="line">
        <span v-if="task">{{ task.result || label(task.phase) }} · {{ short(task.operationId) }}</span>
        <RouterLink to="/monitor">查看任务 <ArrowRight /></RouterLink
        ><RouterLink to="/versions">查看版本回执 <ArrowRight /></RouterLink>
      </div>
    </template>

    <template v-else-if="id === 10 || id === 19">
      <div class="line">
        <h2><FileCheck2 /> {{ fixture ? '虚构技术任务' : '技术任务' }}</h2>
        <em>{{ task ? task.result || label(task.phase) : '尚无任务' }}</em>
      </div>
      <div class="tech-facts">
        <div>
          <small>运行控制</small><strong>{{ label(state.control.run) }}</strong>
        </div>
        <div>
          <small>最迟让行</small><strong>{{ clock(x.deadline ?? undefined) }}</strong>
        </div>
        <div>
          <small>回退 / 释放</small><strong>{{ x.rollbackState }} · {{ x.releaseState }}</strong>
        </div>
        <div>
          <small>协作方</small><strong>{{ x.collaboration }}</strong>
        </div>
      </div>
      <div v-if="task" class="tech-id">
        <span
          >{{ task.stepId }} · {{ task.unitId }} · 尝试 {{ task.attemptId }} ·
          {{ clock(task.recordedAt) }} 已入账</span
        >
        <span>任务 {{ task.taskId }}</span
        ><span>操作 {{ task.operationId }}</span>
      </div>
      <p>
        控制服务{{ d.online ? '在线' : '待核' }} · 技术执行器未启动，无心跳或资源峰值 · Basalt
        未连接。无技术断点，更新步、微批、待提交量和下一批均不适用。
      </p>
      <p v-if="fixture">{{ x.next }} 不可按编号自检断点恢复技术任务。</p>
      <div class="line">
        <RouterLink to="/versions">版本回执 <ArrowRight /></RouterLink>
        <RouterLink to="/validation">查看报告 <ArrowRight /></RouterLink>
        <RouterLink v-if="id === 10" to="/handoff">查看原操作 <ArrowRight /></RouterLink>
      </div>
      <form
        v-if="id === 19"
        class="actions"
        @submit.prevent="d.lookup(formId || d.unknown || task?.operationId || d.recent)"
      >
        <input
          v-model.trim="formId"
          aria-label="原操作号"
          autocomplete="off"
          maxlength="32"
          :placeholder="d.unknown || task?.operationId || d.recent || '输入 32 位原操作号'"
        />
        <button :disabled="!d.online || d.busy">按原号查账</button>
        <span v-if="receipt" role="status" data-testid="found">
          <strong v-if="receipt.experiment"
            >{{ receipt.experiment.revision === x.revision ? '当前修订' : '历史修订' }} r{{
              receipt.experiment.revision
            }}
            · {{ receipt.experiment.unitId }} ·
          </strong>
          {{ label(receipt.action) }} · {{ label(receipt.status) }} · {{ receipt.operationId }}
          {{ receipt.taskId ? ' · 任务 ' + receipt.taskId + ' · 尝试 ' + receipt.attemptId : '' }}</span
        >
      </form>
    </template>

    <template v-else-if="id === 13">
      <div class="line">
        <h2>技术版本 · 仅核对回执</h2>
        <em>{{ x.rollbackState }}</em>
      </div>
      <p v-if="!x.artifacts.length">尚无 O、N0 或 N1 引用。加载、实推及回退均未执行。</p>
      <div v-else class="tech-artifacts">
        <article v-for="a in x.artifacts" :key="a.name" :data-package="a.name">
          <strong>{{ a.name }} · {{ a.ref || '无引用' }}</strong>
          <div class="row">
            构建<span>{{ a.build }}</span>
          </div>
          <div class="row">
            加载身份<span>{{ a.loaded || '未加载' }}</span>
          </div>
          <div class="row">
            实推<span>{{ a.inference }}</span>
          </div>
          <div class="row">
            释放<span>{{ a.release }}</span>
          </div>
          <p>{{ a.reason }} · 仅技术验证</p>
        </article>
      </div>
      <div class="line">
        <RouterLink to="/validation">查看分项证据 <ArrowRight /></RouterLink
        ><RouterLink to="/handoff">交接与让行 <ArrowRight /></RouterLink>
      </div>
    </template>

    <template v-else-if="id === 12">
      <div class="line">
        <h2>技术对照 · 脱敏汇总</h2>
        <RouterLink to="/validation">查看验证中心 <ArrowRight /></RouterLink>
      </div>
      <p>分开统计场景族、题目与输出配对。首答不揭示，耗时未测，不参与人格盲评。</p>
      <p v-if="!x.comparisons.length">G0/G1、N0/N1、O/N0 和 O/N1 均无对照证据。</p>
      <div v-for="c in x.comparisons" :key="c.pair" class="row">
        <strong>{{ c.pair }}</strong>
        <template v-if="c.transitions">
          <span
            >{{ c.families }} 族 · {{ c.questions }} 题 · {{ c.pairs }} 对 · 重复 {{ c.repeats }} 次 ·
            缺失 {{ c.missing }}<br />
            错转对 {{ c.transitions[0] }} · 对转错 {{ c.transitions[1] }} · 均对 {{ c.transitions[2] }} ·
            均错 {{ c.transitions[3] }}</span
          >
          <span
            >净变化 {{ c.net }} 题<br /><small>{{ c.evidenceRef }}</small></span
          >
        </template>
        <small v-else>未比较 · 分母未知</small>
      </div>
      <p v-if="fixture">{{ x.next }}</p>
      <RouterLink to="/versions">查看回退状态 <ArrowRight /></RouterLink>
    </template>

    <template v-else-if="id === 14">
      <div class="line">
        <h3>实验授权与退出</h3>
        <em>{{ state.buildId }} · {{ state.verification.ML01.status }}</em>
      </div>
      <p>真实工具与模型均未配置。仅开放无模型对接，变更时段会使旧确认失效。紧急让行优先停止派发。</p>
      <p v-if="fixture">
        本隔离实例以自检时段限制虚构回执登记。时段不授权模型操作，登记不会启动编号任务。
      </p>
      <RouterLink to="/validation">核对实验修订 <ArrowRight /></RouterLink>
    </template>

    <div v-for="a in actions" :key="a.action" class="actions">
      <button
        class="primary"
        :disabled="!!a.reason || !d.writable"
        @click="d.prepare(a.action, a.params)"
      >
        {{ a.title }}
      </button>
      <span v-if="a.reason">{{ state.errors[a.reason] || a.reason }}</span>
      <RouterLink
        v-if="['WINDOW_UNKNOWN', 'EXIT_MARGIN_LOW', 'CLOCK'].includes(a.reason || '')"
        to="/settings"
        >管理时段 <ArrowRight
      /></RouterLink>
      <small v-if="a.action === 'd1.select'">同步切换所有已配对窗口。历史回执保留。</small>
    </div>
  </section>
</template>
