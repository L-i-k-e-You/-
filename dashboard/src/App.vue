<script setup lang="ts">
import { ref, watch, nextTick, computed, onErrorCaptured } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import {
  Menu,
  X,
  ShieldCheck,
  LockKeyhole,
  UserRound,
  Settings,
  Pause,
  BookOpen,
  RotateCcw,
} from 'lucide-vue-next';
import { groups, labels, icons, paths, scenes, isExperience } from './pages';
import { useDesk } from './store';
import { enter, finish } from './sessions';
import { useTrial } from './trial';
const t = useTrial();
import Panels from './Panels.vue';
const d = useDesk(),
  route = useRoute(),
  router = useRouter();
const doc = document;
const dialog = ref<HTMLDialogElement>(),
  nav = ref(false),
  error = ref(false),
  open = ref<HTMLButtonElement>();
const page = computed(() => Number(route.meta.id)),
  nextScene = ref('');
function change(scene: string) {
  if (d.dirty) {
    nextScene.value = scene;
    d.modal = '放弃草稿并重置';
    return;
  }
  reset(scene);
}
function closeNav() {
  nav.value = false;
  nextTick(() => open.value?.focus());
}
function reset(scene: string) {
  d.reset(scene);
  error.value = false;
}
function go(id: number) {
  if (!d.block(id)) {
    nav.value = false;
    if (isExperience(id)) enter(id, router);
    else router.push(paths[id - 1]);
  }
}
watch(
  () => d.modal,
  async (val) => {
    if (val) d.expected = d.controlVersion;
    await nextTick();
    if (val && !dialog.value?.open) dialog.value?.showModal();
    else if (!val) dialog.value?.close();
  },
);
watch(page, async () => {
  nav.value = false;
  error.value = false;
  await nextTick();
  doc.querySelector<HTMLElement>('h1')?.focus({ preventScroll: true });
});
onErrorCaptured(() => {
  error.value = true;
  return false;
});
</script>
<template>
  <div @keydown.esc="nav && closeNav()">
    <div class="shade" v-if="nav" @click="nav = false"></div>
    <aside :class="{ expanded: nav }" :inert="!!d.modal">
      <div class="brand">
        <img src="/book.png" alt="" width="44" />
        <div>维多利加<small>模型研究与训练中心</small></div>
        <button class="mobile" @click="closeNav" aria-label="关闭导航"><X /></button>
      </div>
      <nav aria-label="研究中心">
        <section v-for="(ids, group) in groups" :key="group">
          <small>{{ group }}</small>
          <button
            v-for="id in ids"
            :key="id"
            :title="labels[id - 1] + ' ' + d.block(id)"
            :aria-label="labels[id - 1]"
            :aria-current="page === id ? 'page' : undefined"
            :disabled="!!d.block(id)"
            @click="go(id)"
          >
            <component :is="icons[id - 1]" /><span
              >{{ id === 18 ? '技术可行性验证' : id === 19 ? '自主推进与交接' : labels[id - 1]
              }}<small v-if="isExperience(id) && d.block(id)" class="reason">{{
                d.block(id)
              }}</small></span
            >
            <em v-if="id === 6">{{ d.pending.length }}</em><small v-if="d.block(id)"
              >{{ isExperience(id) ? '' : d.block(id) }}<LockKeyhole v-if="isExperience(id)"
            /></small>
          </button>
        </section>
      </nav>
      <button
        :aria-current="page === 14 ? 'page' : undefined"
        aria-label="系统设置"
        title="系统设置"
        @click="go(14)"
      >
        <Settings /><span>系统设置</span>
      </button>
    </aside>
    <div class="shell" :inert="nav">
      <header>
        <button
          class="mobile"
          aria-label="打开导航"
          ref="open"
          @click="
            nav = true;
            nextTick(() => doc.querySelector<HTMLElement>('.expanded button')?.focus());
          "
        >
          <Menu />
        </button>
        <div class="source"><em>演示数据</em> 未连接真实服务</div>
        <span class="priority"><ShieldCheck />第六阶段优先</span
        ><span class="owner">{{ d.controller }}</span>
        <button @click="d.modal = '本人接管'">演示接管<UserRound /></button>
        <button
          class="yield"
          :disabled="d.session ? !!d.stopped : !d.canYield"
          @click="d.session ? (d.stopped = '资源需要让行') : d.yieldNow()"
        >
          演示让行<Pause />
        </button>
      </header>
      <main>
        <div class="heading">
          <h1 tabindex="-1">{{ labels[page - 1] }}</h1>
          <small>演示 · {{ d.stale ? '最后观测' : '快照' }} 19:42</small>
          <div class="tools">
            <div class="tabs presets" v-if="page === 1 && !d.session">
              <button
                v-for="s in ['全部可用', '部分可用', '训练中']"
                :class="{ active: d.scene === s }"
                @click="change(s)"
              >
                {{ s }}
              </button>
            </div>
            <label
              >演示场景
              <select
                :disabled="!!d.session || d.starting || d.closing"
                aria-label="演示场景"
                :value="d.scene"
                @change="
                  change(($event.target as HTMLSelectElement).value);
                  ($event.target as HTMLSelectElement).value = d.scene;
                "
              >
                <option v-for="s in scenes" :key="s">{{ s }}</option>
              </select></label
            >
            <button
              :disabled="!!d.session || d.starting || d.closing"
              aria-label="重置演示"
              title="重置演示"
              @click="change('等待时段')"
            >
              <RotateCcw />
            </button>
          </div>
        </div>
        <div class="hint line" v-if="d.session">
          {{ d.stopped || '请先结束当前体验再切换场景或重置。'
          }}<button v-if="page !== d.session" @click="go(d.session)">返回会话</button
          ><button v-if="page !== d.session" @click="finish(router)">结束体验</button>
        </div>
        <div class="alert" v-if="d.unavailable">
          {{ d.unavailable }} ·
          {{
            d.stale
              ? '仅显示最后记录，状态未知'
              : d.canYield
                ? '只能查看，已授权的紧急让行仍可用'
                : '只能查看，操作未获授权'
          }}<button v-if="d.stale" @click="change('等待时段')">重新读取</button>
        </div>
        <div class="bar" v-if="page !== 1 && !d.session">
          <span
            >演示 · T04 / {{ d.attempt }} · {{ d.status }} · {{ d.position }} · 控制 v{{
              d.controlVersion
            }}</span
          ><span>{{ d.canYield ? '可立即让行' : d.unavailable || '当前无需或已提交让行' }}</span>
        </div>
        <div v-if="page !== 18 && [9, 10, 11, 12, 13, 14].includes(page)" class="trail">
          <RouterLink to="/validation">返回技术验证 · V{{ t.index }}</RouterLink
          ><span>实验 S01 / r{{ t.rev }} · {{ t.stateAt(t.index) }}</span>
          <RouterLink to="/handoff">自主推进与交接</RouterLink>
        </div>
        <div v-if="error" class="alert">页面异常，请重置演示。最后状态 {{ d.status }}</div>
        <router-view v-else v-slot="{ Component }"
          ><KeepAlive :key="d.revision"><component :is="Component" :key="page" /></KeepAlive
        ></router-view>
        <footer>
          <BookOpen /> <span role="status">演示 · {{ d.note }}</span
          ><button v-if="page !== 1" class="link" @click="d.modal = '交接摘要'">交接摘要</button>
        </footer>
      </main>
    </div>
    <dialog ref="dialog" @cancel.prevent="d.modal = ''" @click.self="d.modal = ''">
      <section v-if="d.modal">
        <div class="line">
          <h2>{{ d.modal }}</h2>
          <button autofocus aria-label="关闭" @click="d.modal = ''"><X /></button>
        </div>
        <p class="gold">演示数据 · 未连接真实服务</p>
        <template v-if="d.modal === '放弃草稿并重置'"
          ><p>未提交的判断和本次操作将丢失。</p>
          <button @click="d.modal = ''">取消</button
          ><button @click="reset(nextScene)">放弃草稿并重置</button></template
        >
        <Panels v-else />
      </section>
    </dialog>
  </div>
</template>
