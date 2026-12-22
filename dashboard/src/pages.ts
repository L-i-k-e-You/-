import {
  LayoutGrid,
  BookOpen,
  Feather,
  NotebookText,
  Search,
  ClipboardCheck,
  Layers,
  Database,
  SlidersHorizontal,
  Activity,
  Box,
  FlaskConical,
  GitBranch,
  Settings,
  MessagesSquare,
  Globe,
  ListChecks,
  Waypoints,
} from 'lucide-vue-next';
export const labels =
  '工作台 原作阅读 人格提取 人格档案 证据管理 审核中心 数据制作 数据版本 训练控制台 训练监控 重新量化 模型实验室 版本管理 系统设置 纯模型体验 人格增强体验 完整_Rel_体验 技术可行性验证中心 自主推进与交接中心'
    .split(' ')
    .map((t) => t.replaceAll('_', ' '));
export const paths =
  'home reading extraction profile evidence review samples datasets training monitor quantization lab versions settings experience/model experience/persona experience/rel validation handoff'
    .split(' ')
    .map((s) => '/' + s);
export const icons = [
  LayoutGrid,
  BookOpen,
  Feather,
  NotebookText,
  Search,
  ClipboardCheck,
  Layers,
  Database,
  SlidersHorizontal,
  Activity,
  Box,
  FlaskConical,
  GitBranch,
  Settings,
  Feather,
  MessagesSquare,
  Globe,
  ListChecks,
  Waypoints,
];
export const groups: Record<string, number[]> = {
  总览: [1, 19],
  阅读与人格: [2, 3, 4, 5, 6],
  训练数据: [7, 8],
  模型与评估: [18, 9, 10, 11, 12, 13],
  体验维多利加: [15, 16, 17],
};
export const ready = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19];
export const isExperience = (id: number) => groups.体验维多利加.includes(id);
export const modes = [
  '最小身份提示，不使用档案或记忆',
  '加入已审核档案与获准知识',
  '独立环境与获准的长期记忆',
];
export const combos = [
  '全部禁用',
  '仅纯模型',
  '仅人格增强',
  '前两项可用',
  '仅完整 Rel',
  '纯模型与 Rel',
  '人格与 Rel',
  '全部可用',
];
export const scenes = [
  ...combos,
  'D04 协作离线',
  'D04 保存失败',
  '权限过期',
  '心跳过期',
  '零更新',
  '非有限值',
  '打包回执未知',
  '启动回执未知',
  '时段到期',
  '仅本人意见',
  '技术验证包',
  '部分可用',
  '训练预检',
  '时段不足',
  '断点缺失',
  '模拟量化',
  '检查点未打包',
  '等待时段',
  '训练中',
  '释放待核',
  '显存待核',
  '进程待核',
  '请求失联',
  '快照过期',
  '审核冲突',
  '事件缺口',
  '断点不兼容',
  '显存不足',
  '服务离线',
  '无权限',
  '已完成待审',
  '无任务',
  '读取失败',
  '慢速读取',
];
