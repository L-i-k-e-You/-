import type { Router } from 'vue-router';
import { useDesk } from './store';
import { paths, isExperience } from './pages';
// Browser-local arbitration. No conversation text, permissions or task payload travels between tabs.
const name = 'victorique-demo-session';
const bus = new BroadcastChannel(name);
let release: (() => void) | undefined;
let operation: Promise<unknown> | undefined;
async function sync() {
  const d = useDesk();
  if (!d.supports) return;
  const locks = await navigator.locks.query();
  d.other = !d.session && !!locks.held?.some((lock) => lock.name === name);
}
export function syncLocks() {
  bus.onmessage = sync;
  window.addEventListener('focus', sync);
  window.addEventListener('pageshow', sync);
  window.addEventListener('pagehide', () => {
    release?.();
    bus.postMessage('changed');
  });
  void sync();
}
export function enter(id: number, router: Router) {
  const d = useDesk();
  if (!isExperience(id) || d.starting || d.block(id)) return;
  if (d.session === id) {
    void router.push(paths[id - 1]);
    return;
  }
  const version = d.version;
  d.starting = true;
  operation = navigator.locks
    .request(name, { ifAvailable: true }, async (lock) => {
      d.starting = false;
      if (!lock) {
        d.other = true;
        d.note = '另一窗口已在体验';
        return;
      }
      if (version !== d.version || d.block(id)) return;
      d.session = id;
      d.messages = [];
      d.draft = '';
      bus.postMessage('changed');
      const wait = new Promise<void>((resolve) => (release = resolve));
      await router.push(paths[id - 1]);
      await wait;
      d.messages = [];
      d.draft = '';
      d.session = 0;
      release = undefined;
    })
    .catch(() => {
      d.supports = false;
      d.starting = false;
      d.note = '会话锁不可用';
    })
    .finally(() => {
      bus.postMessage('changed');
    });
}
export async function finish(router: Router) {
  const d = useDesk();
  if (d.closing) return;
  d.closing = true;
  release?.();
  await operation;
  await sync();
  d.closing = false;
  d.record('体验已结束，已清空本次上下文并重新核对条件');
  await router.replace('/home');
}
export function send(id: number) {
  const d = useDesk(),
    ask = d.draft.trim();
  if (!isExperience(id) || id !== d.session || d.shared || !ask) return;
  const reply = [
    '这是一条纯模型占位回复。本次只保留当前窗口内的对话。',
    '这是人格增强模式的固定演示回复。未读取个人记忆。',
    '这是完整架构的固定演示回复。模拟记忆仅限本次会话。',
  ][id - 15];
  d.messages.push({ ask, reply });
  d.draft = '';
}
