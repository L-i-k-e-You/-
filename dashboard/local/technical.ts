export type FixtureTask = {
  revision: number;
  stepId: string;
  unitId: string;
  taskId: string;
  attemptId: number;
  operationId: string;
  recordedAt: number;
  result: string | null;
  phase: string;
  reasonCode: string | null;
};
export type Step = {
  stepId: string;
  title: string;
  state: string;
  nextPage: number;
  missingEvidence: string[];
  requiredEvidence: string[];
  evidence: { name: string; at: number; evidenceRef: string; outcome: string }[];
  units: FixtureTask[];
  metric: {
    metricId: string;
    value: number;
    unit: string;
    denominator: number;
    thresholdRef: string;
  } | null;
};
export type Plan = {
  revision: number | null;
  digest: string | null;
  status: string;
  executable: false;
  frozen: false;
  passed: null;
};
export type Dossier = {
  draft: {
    revision: number;
    scope: string;
    partitions: { name: string; purpose: string }[];
    split: string;
    rubric: {
      families: number;
      conditions: number;
      unknown: number;
      unrelated: number;
      minNet: number;
      minRetentionPercent: number;
      repeats: number;
      method: string;
      controls: string;
      invalid: string;
      delivery: string;
    };
    decode: { seed: number; maxTokens: number; timeoutSeconds: number; mode: string };
    training: {
      layers: number[];
      projections: string[];
      rank: number;
      alpha: number;
      dropout: number;
      bias: string;
      batch: number;
      accumulate: number;
      sequence: number;
      steps: number;
      saveEvery: number;
      lr: number;
      seed: number;
      optimizer: string;
      freeze: string;
    };
    budget: {
      ramGiB: number;
      vramGiB: number;
      unitMinutes: number;
      exitMinutes: number;
      totalMinutes: number;
      note: string;
      stop: string;
    };
    tolerance: string;
    probes: string[];
    alignment: string;
    permissions: Record<string, boolean>;
  };
  counts: {
    ruleCount: number;
    total: number;
    maxBaseline: number;
    targets: number;
    microBatches: number;
  };
  sources: {
    repo: string;
    revision: string;
    license: string;
    bytes: number;
    files: { path: string; bytes: number; sha256: string }[];
    companions: string[];
  }[];
  origin: {
    commonBackbone: null;
    auxiliaryOnly: string;
    checkpoint: string;
    mixedChanged: string[];
    nvMixedChanged: string[];
  };
  host: {
    at: string;
    os: string;
    cpu: string;
    ram: number;
    gpu: string;
    vram: number;
    driver: string;
    python: string;
    pythonCompatible: boolean;
    packages: Record<string, string | null>;
  };
  disk: {
    free: number;
    gap: number;
    required: number;
    parts: Record<string, number>;
    schedulable: false;
  };
  missing: { V0: string[]; V1: string[] };
  tools: { repo: string; revision: string }[];
  drafter: { repo: string; revision: string };
  evidence: Record<string, string>;
};
export type Tech = {
  plan?: Plan;
  plannedPartitions?: number;
  dossier?: Dossier;
  priorReview: { completed: boolean; status: string; baseline?: string; date?: string };
  viewOnly?: boolean;
  contract: number;
  integration: string;
  mode: 'local' | 'fixture';
  experimentId: string | null;
  revision: number | null;
  inputDigest: string | null;
  revisions: { revision: number; title: string }[];
  reasons: string[];
  steps: Step[];
  task: FixtureTask | null;
  checked: number | null;
  current: string | null;
  deadline: number | null;
  collaboration: string;
  technicalVerdict: string;
  rollbackState: string;
  releaseState: string;
  next: string;
  controlVersion: number;
  fixtureVersion?: number;
  policyVersion: number;
  accepted: boolean;
  realExecution: boolean;
  personaTraining: boolean;
  manifest: { id: string; partitions: number; purpose: string } | null;
  artifacts: {
    name: string;
    ref: string | null;
    build: string;
    loaded: string | null;
    inference: string;
    release: string;
    reason: string;
  }[];
  comparisons: {
    pair: string;
    families: number | null;
    questions: number | null;
    pairs: number | null;
    repeats: number | null;
    missing: number | null;
    transitions: number[] | null;
    net: number | null;
    evidenceRef: string | null;
  }[];
  actions: {
    page: number;
    title: string;
    reason: string | null;
    action: string;
    params: Record<string, unknown>;
  }[];
};

export const integration = 'ML02-D2.1';
function validPlan(x: Tech) {
  const p = x.plan,
    d = x.dossier;
  if (x.mode === 'fixture') return !p && !d;
  if (!p || p.executable !== false || p.frozen !== false || p.passed !== null) return false;
  if (p.revision === null) return !d && p.digest === null;
  if (p.revision !== 1 || !/^[a-f0-9]{64}$/.test(p.digest ?? '')) return false;
  if (x.viewOnly) return !d;
  return (
    d?.draft?.revision === p.revision &&
    d.origin?.commonBackbone === null &&
    d.disk?.schedulable === false &&
    d.sources?.length === 2 &&
    Object.entries(d.draft.permissions ?? {})
      .filter(([, enabled]) => enabled)
      .map(([key]) => key)
      .sort()
      .join() === 'offlineChecks,projectInventory,publicMetadata'
  );
}
export function compatible(x: Tech | undefined, control: number, policy: number) {
  return x &&
    x.contract === 1 &&
    x.integration === integration &&
    validPlan(x) &&
    x.accepted === false &&
    x.realExecution === false &&
    x.personaTraining === false &&
    x.controlVersion === control &&
    x.policyVersion === policy &&
    Array.isArray(x.steps) &&
    x.steps.length === (x.viewOnly ? 0 : 8) &&
    x.steps.every(
      (step, i) =>
        step.stepId === 'V' + i &&
        [9, 10, 11, 12, 13].includes(step.nextPage) &&
        Array.isArray(step.missingEvidence) &&
        Array.isArray(step.evidence) &&
        Array.isArray(step.units),
    ) &&
    Array.isArray(x.actions) &&
    Array.isArray(x.artifacts) &&
    Array.isArray(x.comparisons) &&
    ((x.mode === 'local' &&
      x.revision === null &&
      !x.actions.length &&
      !x.task &&
      !x.manifest &&
      !x.artifacts.length &&
      !x.comparisons.length &&
      x.steps.every((step) => step.state === '未验证')) ||
      (x.mode === 'fixture' &&
        x.revision &&
        x.experimentId &&
        x.actions.every((a) => ['d1.record', 'd1.select', 'd1.reconnect'].includes(a.action))))
    ? x
    : undefined;
}
