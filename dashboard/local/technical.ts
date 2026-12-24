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
  progressSummary?: { label: string; state: string; detail: string }[];
  conditionalTrial?: boolean;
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

export const integration = 'ML02-D3.0';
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
    (x.progressSummary === undefined || (Array.isArray(x.progressSummary) && x.progressSummary.length <= 12 && x.progressSummary.every(row => row && typeof row.label === 'string' && typeof row.detail === 'string' && typeof row.state === 'string'))) &&
    x.accepted === false &&
    (x.realExecution === false || (x.conditionalTrial === true && x.mode === 'local' && x.realExecution === true)) &&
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
    ((x.mode === 'local' && x.conditionalTrial === true && x.revision === 13 &&
      x.experimentId === 'ML02-dual-20261223' && x.inputDigest === '934bed6b1e7816d303869e82d67fb3f969aba80d2edfabc43633763a7509ffe0' &&
      x.actions.every((a) => {
        const keys: Record<string,string> = {"v5aligned":"ML02:V5:aligned-unit-16:8b960027f19c","galigned":"ML02:V5:aligned-unit-first:8b960027f19c","greform":"ML02:V5:matched-compute-eval:4abc3c8690c2","v5reformresume":"ML02:V5:matched-resume12:046f93e3d49a","v5reform":"ML02:V5:matched-supervision-only:71a47fc0ad82","gunit":"ML02:V5:one-comparison-one-mark:cb49ba778375","gmap":"ML02:V5:codebook-public-diagnosis:7da6f1dff5cd","gtask":"ML02:V5:explicit-deliverable-diagnosis:3101e8a6ab92","gbrief":"ML02:V5:public-1sentence-diagnosis:044a7cbd24be","gsuperbase":"ML02:V5:public-headroom-before-supervision:103465d5e064","gtrainprob":"ML02:V5:native-trained-causal:33a081c33449","v5second":"ML02:V5:owner-second-epoch:a6497b51662e","gsecond":"ML02:V5:public-paired-32:82857c0c3343","env":"ML02:V2:startup:cpuonly","v2g":"ML02:V2:QSA:native:96e2acce","os":"ML02:V3:original:stdio:018fd483de95","n0":"ML02:V3:RadixArk:N0:cpu","n0r":"ML02:V3:N0:stdio:cba77972","hc":"ML02:V3:same-Radix:hc-fp8:efa047785c37","oh":"ML02:V3:O:HC-pair:efa047785c37","hr":"ML02:V3:N0:HC-pair:efa047785c37","hc1":"ML02:V3:vendor:one-copy:81d314ec135c","hc1r":"ML02:V3:native:one-copy-quiet:7c87ab317321","v4":"ML02:V4:synthetic:steps1-4-native-save:18d04a2e6e4b","v5":"ML02:V5:synthetic:resume5-16-native-deferred:75804e319940","g0dev":"ML02:V5:G0:public-calibration:ca927168d4fe","g1dev":"ML02:V5:G1:public-calibration:ca927168d4fe","gprob":"ML02:V5:official-CPU:causal-logprob:21f343d855e1","gdev192":"ML02:V5:official-CPU:public-first-192:34067c876364","gdevcpu":"ML02:V5:official-CPU:public-stops-and-panel:b9496a58b1eb","g0cpu":"ML02:V5:G0:official-CPU-reference:023432e91f52","g0panel":"ML02:V5:G0:fixed-dev-panel:a1285ca0e251","g0eager":"ML02:V5:G0:vendor-eager-verified:5dea48aa770c","g1eager":"ML02:V5:G1:vendor-eager-verified:5dea48aa770c","g0warm":"ML02:V5:G0:native-priming:a40e48235dab","g1warm":"ML02:V5:G1:native-priming:a40e48235dab"};
        const m=/^ml02\.([a-z0-9]+)\.(window|build)$/.exec(a.action);
        if (!m || !Object.prototype.hasOwnProperty.call(keys,m[1]) || a.page !== 11 || a.params.inputs !== x.inputDigest || a.params.scope !== keys[m[1]]) return false;
        return m[2]==='window' ? a.params.seconds === 2400 && a.params.margin === 600 && a.params.exclusive === true && Object.keys(a.params).length===5 : Object.keys(a.params).length===2;
      })) || (x.mode === 'local' &&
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
