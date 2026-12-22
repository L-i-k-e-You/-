import { createApp } from 'vue';
import { createPinia } from 'pinia';
import { createRouter, createWebHashHistory } from 'vue-router';
import { paths, labels, ready } from '../src/pages';
import App from './App.vue';
import LocalPage from './LocalPage.vue';
import '../src/theme.css';
import './local.css';
const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    ...ready.map((id) => ({ path: paths[id - 1], component: LocalPage, meta: { id } })),
    { path: '/:unknown(.*)*', redirect: '/home' },
  ],
  scrollBehavior: () => ({ top: 0 }),
});
router.afterEach((to) => {
  document.title = labels[Number(to.meta.id) - 1] + ' · 本地控制服务';
});
createApp(App).use(createPinia()).use(router).mount('#app');
