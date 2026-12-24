// Focused no-service D2 regression: real backend snapshots (empty isolated fixtures)
// -> actual per-page projection -> frontend compatible() -> original Vue template region.
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const req = require('node:module').createRequire(path.resolve('dashboard/package.json'));
const cp = require('node:child_process'), vue = req('vue'), ts = req('typescript');
const { renderToString } = req('@vue/server-renderer');
const source = fs.readFileSync('dashboard/local/App.vue', 'utf8');
const template = req('@vue/compiler-sfc').parse(source).descriptor.template.content;
function region(node) {
  if (node.props?.some(p => p.name === 'data-testid' && p.value?.content === 'source')) return node;
  for (const child of node.children ?? []) { const hit = region(child); if (hit) return hit; }
}
const render = vue.compile(region(req('@vue/compiler-dom').baseParse(template)).loc.source);
const out = {};
const technical = fs.readFileSync('dashboard/local/technical.ts', 'utf8');
new Function('exports', ts.transpileModule(technical, { compilerOptions: { module: ts.ModuleKind.CommonJS } }).outputText)(out);
const payloads = JSON.parse(cp.execFileSync('runtime/venv/Scripts/python.exe',['-X','utf8','-I','-B','-c',String.raw`
import copy,json,sys
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'tests')]
from backend.api import snapshot
from backend.control import Center
from backend.ml02_exec import ML02Center
from backend.platform_win import ROOT,restrict,uid
from backend.ml02 import for_page
from d1_fixture import FixtureCenter
rows=[]
for cls,prefix in [(Center,'run-'),(ML02Center,'ml02-stage-view-'),(FixtureCenter,'d1-')]:
    path=ROOT/'tmp'/(prefix+uid())
    path.mkdir(exist_ok=False)  # exclusively owned, never a pre-existing ledger
    c=cls(restrict(path))
    try:
        snap=snapshot(c,'synthetic-only')
        for page in range(1,20):
            s=for_page(copy.deepcopy(snap),page)
            rows.append([page,s['control']['version'],s['policies']['revision'],s['verification']['ML02']])
    finally:
        c.data.db.close()
        for leaf in ('ledger.db','initialized'):
            (path/leaf).unlink(missing_ok=True)
        for sub in ('points','runs'):
            (path/sub).rmdir()  # empty synthetic work areas only
        path.rmdir()  # refuses unknown files
print(json.dumps(rows))
`], {encoding:'utf8',maxBuffer:16*1024*1024,windowsHide:true}));
(async () => {
  const counts={local:0,fixture:0,invalid:0};
  for (const [page,control,policy,x] of payloads) {
    for (const bad of [false,true]) {
      const v = bad ? {...x,contract:99} : x;
      if (x.conditionalTrial) assert.equal(!!out.compatible({...x,revision:123456},control,policy),false,'unknown revision denied');
      const tech = out.compatible(v,control,policy);
      assert.equal(!!tech,!bad,'compatible');
      const html = await renderToString(vue.createSSRApp({render,setup:()=>({
        d:{online:true,pairedMode:x.mode,tech},s:{instanceId:'synthetic',dataEpoch:'synthetic'},short:v=>v})}));
      assert.equal(html.includes('协议不兼容'),bad,x.mode+' UI'+page);
      counts[bad?'invalid':x.mode]++;
    }
  }
  assert.deepEqual(counts,{local:38,fixture:19,invalid:57});console.log(JSON.stringify(counts));
})().catch(e=>{console.error(e.message);process.exitCode=1});
