const fs = require('node:fs');
const root = '../output/F6/';
const run = JSON.parse(
  fs
    .readFileSync(root + 'runs.jsonl', 'utf8')
    .trim()
    .split('\n')
    .at(-1),
);
if (
  run.bad.length ||
  run.log.some((s) => s.startsWith('FAIL')) ||
  !run.log.some((s) => s.startsWith('C23 '))
)
  throw Error('等待 C23 联查通过');
const labels =
  '工作台 原作阅读 人格提取 人格档案 证据管理 审核中心 数据制作 数据版本 训练控制台 训练监控 重新量化 模型实验室 版本管理 系统设置 纯模型体验 人格增强体验 完整_Rel_体验 技术可行性验证中心 自主推进与交接中心'
    .replaceAll('_', '　')
    .split(' ');
const extra = {
  initial: 'V0 初始受阻',
  'no-load': 'V3 缺加载回执',
  transfer: 'V6 迁移退化',
  report: '验证报告',
  'resume-300': 'D04 恢复预览',
  'save-failed': '存档失败',
  diff: '交还差异',
  'PK-014': '打包回执未知',
  ineligible: '仅本人意见',
  isolate: '争议组隔离',
  '07-blind': '独立首判',
  '08-reveal': '提交后揭示',
  '05-released': '已让行',
  '06-pending': '释放待核',
  'dark-reading': '深色阅读 · 窄窗',
};
function ref(file, name) {
  if (!fs.statSync(root + file + '.png').size) throw Error(file);
  return '<a href="' + file + '.png">' + name + '</a>';
}
let html =
  '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src &apos;none&apos;; style-src &apos;unsafe-inline&apos;; img-src &apos;self&apos; file:"><title>维多利加 · v1.1 前端复核</title><style>body{background:#0e1918;color:#f2f0e7;font:15px/1.7 Microsoft Yahei,sans-serif;max-width:1440px;padding:2vw;margin:auto}a{color:#debf80;padding:4px 8px;display:inline-block}p,small{color:#b3c4be}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,450px),1fr));gap:22px}article{border-top:2px solid #59654c;background:#162523;padding:12px}img{width:100%;display:block}article>a{display:block}h2{margin:0 0 4px;font-size:19px}nav{margin:12px 0 28px}a:focus-visible{outline:2px solid #8ed9e5}</style><h1>维多利加 · 研究与训练中心</h1><p>v1.1　/　19 页前端演示　/　未连接真实服务　/　本人未验收<br>' +
  run.build +
  ' · Playwright ' +
  run.playwright +
  ' · ' +
  run.time +
  '<br>点击图片打开原图。交互预览请双击项目 dashboard 目录下的「启动预览.cmd」。</p><h2>关键场景</h2><nav>' +
  Object.entries(extra)
    .map(([s, v]) => ref(s, v))
    .join('') +
  '</nav><main>';
for (const i of [18, 19, ...Array.from({ length: 17 }, (_, j) => j + 1)]) {
  const id = 'UI' + String(i).padStart(2, '0'),
    title = id + '　' + labels[i - 1];
  html +=
    '<article><h2>' +
    title +
    '</h2><div>' +
    ref('v1440-' + id, '桌面 1440') +
    ref('v390-' + id, '窄窗 390') +
    '</div>' +
    ref('v1440-' + id, '<img src="v1440-' + id + '.png" alt="' + title + ' 桌面截图">') +
    '</article>';
}
fs.writeFileSync(root + '页面复核_v1.1.html', html + '</main></html>');
console.log('19 页 × 2 个尺寸，另附 ' + Object.keys(extra).length + ' 个场景');
