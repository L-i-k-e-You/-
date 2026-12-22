import { createApp } from 'vue';
import { createPinia } from 'pinia';
import { createRouter, createWebHashHistory } from 'vue-router';
import { labels, paths, ready, isExperience } from './pages';
import { useDesk } from './store';
import Validation from './Validation.vue';
import Handoff from './Handoff.vue';
import App from './App.vue';
import Models from './Models.vue';
import Conversation from './Conversation.vue';
import { syncLocks } from './sessions';
import Research from './Research.vue';
import Data from './Data.vue';
import Home from './Home.vue';
import Review from './Review.vue';
import Settings from './Settings.vue';
import Monitor from './Monitor.vue';
import './theme.css';
const views: Record<number, any> = {
  1: Home,
  2: Research,
  3: Research,
  4: Research,
  5: Research,
  7: Data,
  8: Data,
  9: Models,
  11: Models,
  12: Models,
  13: Models,
  15: Conversation,
  16: Conversation,
  17: Conversation,
  6: Review,
  10: Monitor,
  14: Settings,
  18: Validation,
  19: Handoff,
};
const app = createApp(App).use(createPinia());
const desk = useDesk();
syncLocks();
const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    ...ready.map((i) => ({ path: paths[i - 1], component: views[i], meta: { id: i } })),
    { path: '/:unknown(.*)*', redirect: '/home' },
  ],
  scrollBehavior(_, __, saved) {
    return saved ?? { top: 0 };
  },
});
router.beforeEach((to) => {
  const id = Number(to.meta.id);
  if (isExperience(id) && desk.session !== id) {
    desk.note = desk.block(id) || '请从可用入口确认进入，地址不启动会话';
    return '/home';
  }
  document.title = labels[id - 1] + ' · 演示数据 · 未连接真实服务';
});
window.addEventListener('beforeunload', (e) => {
  if (desk.dirty) {
    e.preventDefault();
    e.returnValue = true;
  }
});
app.use(router).mount('#app');
