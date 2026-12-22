<script setup lang="ts">
import { useDesk } from './store';
import { useRouter, useRoute } from 'vue-router';
import { labels } from './pages';
import { finish, send } from './sessions';
import { ArrowUp, LogOut } from 'lucide-vue-next';
import { nextTick, ref } from 'vue';
const id = Number(useRoute().meta.id),
  d = useDesk(),
  router = useRouter(),
  list = ref<HTMLElement>();
function submit() {
  send(id);
  nextTick(() => {
    if (list.value) list.value.scrollTop = list.value.scrollHeight;
  });
}
</script>
<template>
  <div class="grid split" v-if="d.session === id">
    <section class="panel chat">
      <div class="line">
        <em>Victorique {{ d.version }}</em
        ><button @click="finish(router)">结束体验<LogOut /></button>
      </div>
      <p>仅模拟对话，未连接真实模型。请只输入虚构内容。</p>
      <div class="dialogue" ref="list" role="log" aria-label="本次对话">
        <div class="hello" v-if="!d.messages.length">
          <img :src="'/mark' + (id - 15) + '.png'" width="64" alt="" />
          <h2>{{ labels[id - 1] }}</h2>
          <p>本次上下文独立。回复为固定示例，退出即清空。</p>
        </div>
        <template v-if="!d.stopped" v-for="(m, i) in d.messages" :key="i"
          ><div class="bubble">{{ m.ask }}</div>
          <h3 class="gold">维多利加 · 演示</h3>
          <p>{{ m.reply }}</p></template
        >
      </div>
      <div class="alert" v-if="d.shared">已停止新请求 · {{ d.shared }}。可结束体验。</div>
      <div class="compose">
        <textarea
          v-model="d.draft"
          :disabled="!!d.shared"
          aria-label="演示消息"
          maxlength="600"
          placeholder="仅输入虚构内容，Enter 发送，Shift + Enter 换行"
          @keydown.enter.exact="
            (e) => {
              if (!e.isComposing) {
                e.preventDefault();
                submit();
              }
            }
          "
        ></textarea>
        <div class="line">
          <small>仅本页会话 · 不计入评测或训练</small
          ><button
            class="primary"
            aria-label="发送"
            :disabled="!!d.shared || !d.draft.trim()"
            @click="submit"
          >
            <ArrowUp />
          </button>
        </div>
      </div>
    </section>
    <div>
      <section class="panel mode" :class="'m' + (id - 15)">
        <div class="line">
          <img :src="'/mark' + (id - 15) + '.png'" alt="" width="68" />
          <h3>{{ labels[id - 1] }}</h3>
        </div>
        <div
          class="row"
          v-for="(v, k) in {
            身份提示: id === 15 ? '最小配置' : '档案增强',
            人格档案: id === 15 ? '关闭' : 'P02 r2 · 演示已审',
            知识检索: id === 15 ? '关闭' : 'K12 · 虚构授权',
            外部个人记忆: id === 17 ? '仅会话内模拟读写' : '关闭',
            接入环境: id === 17 ? '独立 Rel 演示' : '本地演示',
            上下文: '仅本次会话',
          }"
        >
          {{ k }}<strong>{{ v }}</strong>
        </div>
      </section>
      <div class="hint">
        {{
          id === 15
            ? '不注入档案、检索或记忆。'
            : id === 16
              ? '仅使用演示档案标识与获准知识标识。'
              : '未连接 Rel，不能写入真实记忆或切换正式模型。'
        }}
      </div>
      <div class="actions" v-if="!d.shared">
        <button
          @click="
            d.draft = '';
            d.messages = [];
            d.stopped = '体验授权已撤回';
          "
        >
          模拟权限撤回</button
        ><button @click="d.stopped = '可用状态已过期'">模拟状态过期</button>
      </div>
    </div>
  </div>
</template>
