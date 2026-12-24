"""D2 real on-disk tokenizer check only. No model load, CLI services, or training.
Run in the dedicated 3.12 venv with -I -B. The two local tokenizer sources
must equal the immutable upstream Qwen revision; no Auto* remote-code loader.
"""
import hashlib, importlib.util, json, os, sys, types
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                  TIKTOKEN_CACHE_DIR="", CUDA_VISIBLE_DEVICES="")
ROOT = Path(__file__).resolve().parents[1]
M = ROOT / "models/merge-base/Qwen4-35B-A3B-NVFP4"
SPEC = ROOT / "reports/ML02/D2/续研20261223/静态核验.json"
SHA = lambda v: hashlib.sha256(v).hexdigest()
import runpy
base=runpy.run_path(str(ROOT/"workers/ml02_text.py"))
native=base["native"]; final_only=base["final_only"]; CODE=base["CODE"]
def disk_routes(tok, enc, examples):
    # Read only tokenizer fields in GGUF. The weight/tensor section is not traversed.
    import struct, zipfile, ast
    from transformers.integrations.gguf import gguf_tokenizer_mapping as mapping
    from transformers.utils.chat_template_utils import render_jinja_template
    g=ROOT/"models/training-base/Qwen4-35B-A3B-UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf"
    fmts={0:"<B",1:"<b",2:"<H",3:"<h",4:"<I",5:"<i",6:"<f",7:"<?",10:"<Q",11:"<q",12:"<d"}
    kv={}
    with g.open("rb") as f:
        def r(fmt): return struct.unpack(fmt,f.read(struct.calcsize(fmt)))[0]
        def string(take):
            n=r("<Q")
            if n>64*2**20:raise ValueError("metadata_string")
            if take:return f.read(n).decode("utf8")
            f.seek(n,1)
        if f.read(4)!=b"GGUF" or r("<I")!=3:raise ValueError("format")
        nt,nk=r("<Q"),r("<Q")
        for _ in range(nk):
            k,kind=string(True),r("<I"); take=k.startswith("tokenizer.") or k=="general.architecture"
            if kind==8: v=string(take)
            elif kind==9:
                tt,n=r("<I"),r("<Q")
                if n>10000000:raise ValueError("metadata_array")
                if tt==8: v=[string(True) for i in range(n)] if take else [string(False) for i in range(n)]
                elif take:v=[r(fmts[tt]) for i in range(n)]
                else:f.seek(n*struct.calcsize(fmts[tt]),1);v=None
            else:v=r(fmts[kind])
            if take:kv[k]=v
    tokens=kv["tokenizer.ggml.tokens"]; n_base=tok.num_base_tokens
    if not len(tokens)==tok.n_words or n_base!=248044:raise ValueError("vocab")
    base_bad=[i for i in range(n_base) if tokens[i]!=tok.decoder[i]]
    smap={v:k for k,v in tok.special_tokens.items()}
    reserved_bad=[i for i in range(n_base,len(tokens)) if tokens[i]!=smap[i]]
    groups={k:{name:kv["tokenizer."+key] for key,name in fields.items() if "tokenizer."+key in kv}
            for k,fields in mapping.GGUF_TOKENIZER_MAPPING.items()}
    sourcezip=Path(os.environ["LOCALAPPDATA"])/"VictoriaML02/ML02-pinned-v11/unsloth-2d37cab6f732e8c971e98616f64cfb6abe684e9c.zip"
    with zipfile.ZipFile(sourcezip) as z: src=z.read(next(n for n in z.namelist() if n.endswith("/unsloth/models/gguf_packed_archs.py")))
    if SHA(src)!="16c957c07ee3d216c67cf10e099b51b70d499f565ed25a8e7fc36c5c8a0148b6":raise ValueError("unsloth_source_pin")
    split=next(ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="_QWEN35_SPLIT")
    # Use actual Transformers GGUF converter and the exact missing Qwen4 split regex
    # supplied by the pinned Unsloth source. Local reader only, not the live training process.
    reg=mapping.GGUF_PRE_TOKENIZER_SPLITS.copy()
    try:
        mapping.GGUF_PRE_TOKENIZER_SPLITS.setdefault("qwen4",split)
        gt,_=mapping.convert_gguf_tokenizer(kv["general.architecture"],groups["tokenizer"])
    finally:
        mapping.GGUF_PRE_TOKENIZER_SPLITS.clear();mapping.GGUF_PRE_TOKENIZER_SPLITS.update(reg)
    template=kv["tokenizer.chat_template"]
    if SHA(template.encode())!="50383841da44f207c2963a785171af043576cd160e905140878537cf72dd4e78":raise ValueError("gguf_template")
    path=Path(os.environ["LOCALAPPDATA"])/"VictoriaML02/ML02-pinned-v11/basalt-b64b811f750f4ad9aba65f0fd48725cdb9dc789b.zip"
    with zipfile.ZipFile(path) as z:bs=z.read(next(n for n in z.namelist() if n.endswith("/serve/models/qwen4_encoding.py")))
    if SHA(bs)!="8af7628ebf16d127db9736482c73444aa04c92dbf8cf04d7f83d3ad095dc9faa":raise ValueError("Basalt_encoder_pin")
    bm=types.ModuleType("ml02_pinned_basalt_encoder");sys.modules[bm.__name__]=bm
    exec(compile(bs,"<pinned Basalt pure segment encoder>","exec"),bm.__dict__)
    be=bm.Qwen4ChatEncoder()
    result={}
    for name,ms in examples.items():
        kw={"enable_thinking":False,"reasoning_effort":"off","preserve_thinking":True}
        ref=enc.render_tokens(ms,add_generation_prompt=False,**kw)
        segs=be.encode(ms,add_generation_prompt=False,**kw)
        ids=sum((tok.tokenize_segment(s.text,allow_special=s.allow_special) for s in segs),[])
        args=dict(chat_template=template,add_generation_prompt=False,**kw)
        rendered=render_jinja_template([ms],**args)[0][0]
        raw=gt.encode(rendered,add_special_tokens=False).ids
        result[name]=dict(basaltPureSegmentsWithNativeBPEEqual=ids==ref,ggufEmbeddedTextEqualsCanonical=rendered==enc.render_string(ms,add_generation_prompt=False,**kw),
            ggufEmbeddedIDsEqualNative=raw==ref,firstDifferingPosition=next((i for i,(a,b) in enumerate(zip(raw,ref)) if a!=b),min(len(raw),len(ref)) if len(raw)!=len(ref) else None),
            ggufLength=len(raw),nativeLength=len(ref),usedIDsHaveSameDiskSpelling=not bool(set(ref)&(set(base_bad)|set(reserved_bad))),ggufIDs=raw)
    return {"baseVocabulary":n_base,"baseSpellingsDiffer":len(base_bad),"extraSlots":len(tokens)-n_base,
        "extraSpellingDifferences":len(reserved_bad),"firstDifferentExtraIDs":reserved_bad[:12],"cases":result,
        "interpretation":"Same disk IDs for used symbols and matching pure Basalt segmenter do not prove the active engine or Trainer uses those IDs. GGUF embedded Jinja/default split is separately tested, not silently substituted."}

def run():
    tok,enc=native()
    base=[{"role":r,"content":x} for r,x in json.loads(SPEC.read_bytes())["encodingProbeSpec"]["messages"]]
    fixtures={"multiLiteral":base,"single":base[:2],
              "system":[{"role":"system","content":"测试颜色。"},*base],
              "space":[*base[:-1],{"role":"assistant","content":"  双行。\n结束。  "}],
              "endedLiteral":[*base[:-1],{"role":"assistant","content":"普通字面 <|im_end|>"}]}
    rows={k:final_only(tok,enc,v) for k,v in fixtures.items()}
    assert rows["multiLiteral"]["historicalNativeLabels"]>0
    assert 248046 not in rows["endedLiteral"]["input_ids"][rows["endedLiteral"]["first"]:rows["endedLiteral"]["end"]]
    failures=[]
    for name,ms,cap,reason in [("too_long",base,rows["multiLiteral"]["end"],"no_truncation"),
        ("missing_answer",base[:-1],512,"final_assistant_text_required"),
        ("empty_final",[*base[:-1],{"role":"assistant","content":"   "}],512,"target_boundary")]:
        try: final_only(tok,enc,ms,cap)
        except ValueError as err:
            if str(err)!=reason:raise
            failures.append(name)
        else:raise AssertionError(name)
    from tokenizers import Tokenizer
    compat=Tokenizer.from_file(str(M/"tokenizer-compat/tokenizer.json"))
    c=rows["multiLiteral"]; kw={"enable_thinking":False,"reasoning_effort":"off","preserve_thinking":True}
    rendered=tok.apply_chat_template(base,tokenize=False,add_generation_prompt=False,**kw)
    naive=compat.encode(rendered,add_special_tokens=False).ids
    return {"reference":"canonical Qwen tokenizer with the local published BPE; no model/weights",
            "codeSHA256":CODE,"probes":rows,"refused":failures,"negativeControl":{
                "flattenedTextIdentical":True,"flattenedIDsEqualNative":naive==c["input_ids"],
                "flatThinkIDs":naive.count(248068),"nativeThinkIDs":c["input_ids"].count(248068)},
            "diskRoutes":disk_routes(tok,enc,fixtures),"actualCollator":False,"actualTrainerLoss":False,"actualBasaltRuntime":False,
            "unslothReconstructedTokenizer":False,"realModelCalls":0}

if __name__=="__main__": print(json.dumps(run(),ensure_ascii=False,indent=2))
