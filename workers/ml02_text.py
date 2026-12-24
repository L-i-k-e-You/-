"""Native text-only inputs for the pinned ML02 dual-model experiment, not formal persona data."""
import hashlib, importlib.util, json, os, sys, types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / "models/merge-base/Qwen4-35B-A3B-NVFP4"
SHA = lambda v: hashlib.sha256(v).hexdigest()
# Independently compared with bytes at Qwen native revision c93e56b8.
CODE = {"encoding_qwen4":"65b904c1196040fce39387469b9c94a80d005a031eef441fdcdc282f2ee50ad7",
        "tokenization_qwen4":"ce4252e2cbc736892abbb28b20270c3aa72246c42699367d926de1128e6eaa18"}

def native():
    # Pinned accompanying data from the source manifest. Do not accept a changed vocab/config.
    data=(M/"tiktoken.model").read_bytes()
    if SHA(data)!="0962a705e31bbe4a227efd28017240ad97378a5aeb16ea0fa0b818048dda7315":raise ValueError("vocabulary_pin")
    cfg=(M/"tokenizer_config.json").read_bytes()
    if hashlib.sha1(b"blob "+str(len(cfg)).encode()+b"\0"+cfg).hexdigest()!="2b41c8b4e2d42db09607c728785cb5e2bb47b60a":raise ValueError("tokenizer_config_pin")
    pkg = types.ModuleType("ml02_qwen_tokenizer")
    pkg.__path__ = []  # only explicitly loaded tokenizer modules; no repo auto-discovery
    sys.modules[pkg.__name__] = pkg
    for name, expected in CODE.items():
        path = M / (name+".py")
        b=path.read_bytes()
        if SHA(b)!=expected: raise ValueError("unapproved tokenizer source")
        spec = importlib.util.spec_from_file_location(pkg.__name__+"."+name,path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
    from tokenizers import AddedToken
    tokcfg=json.loads(cfg)
    tok = mod.Qwen4Tokenizer(str(M/"tiktoken.model"),
        added_tokens_decoder={int(k):AddedToken(**v) for k,v in tokcfg["added_tokens_decoder"].items()})
    return tok, sys.modules[pkg.__name__+".encoding_qwen4"].Qwen4ChatEncoder(tok)

def final_only(tok, encoder, messages, max_length=512):
    if not messages or messages[-1]["role"]!="assistant" or not isinstance(messages[-1].get("content"),str):
        raise ValueError("final_assistant_text_required")
    kw={"enable_thinking":False,"reasoning_effort":"off","preserve_thinking":True}
    prefix=tok.apply_chat_template(messages[:-1], tokenize=True, add_generation_prompt=True,**kw)
    ids=tok.apply_chat_template(messages, tokenize=True,add_generation_prompt=False,**kw)
    if len(ids)>max_length: raise ValueError("no_truncation")
    if ids[:len(prefix)]!=prefix: raise ValueError("prefix_mismatch")
    segs=encoder.encode(messages,add_generation_prompt=False,**kw)
    ids2, native_labels=encoder.to_tokens_and_labels(segs)
    if ids2!=ids: raise ValueError("native_route_mismatch")
    final_start=max(i for i,s in enumerate(segs) if s.tag=="asst/role" and s.text.startswith("<|im_start|>"))
    labels=[]; body=[]; ends=[]; literal_ok=True
    for i,s in enumerate(segs):
        toks=tok.tokenize_segment(s.text,allow_special=s.allow_special)
        if not s.allow_special and "<think>" in s.text: literal_ok &= 248068 not in toks
        allowed=i>final_start and s.tag=="asst/content" and s.trainable and not s.allow_special
        is_end=i>final_start and s.tag=="asst/role" and s.trainable and toks==[248046]
        if allowed:body.extend(range(len(labels),len(labels)+len(toks)))
        if is_end:ends.append(len(labels))
        labels.extend(toks if allowed or is_end else [-100]*len(toks))
    if not body or len(ends)!=1 or body[0]!=len(prefix) or ends[0]!=body[-1]+1:raise ValueError("target_boundary")
    if not literal_ok or labels[-1]!=-100:raise ValueError("literal_or_post_end")
    if any(v!=-100 for v in labels[:len(prefix)]) or not all(labels[i]==ids[i] for i in body+ends):
        raise ValueError("target_label")
    return {"input_ids":ids,"labels":labels,"first":body[0],"end":ends[0],"prefixLength":len(prefix),
            "historicalNativeLabels":sum(x!=-100 for x in native_labels[:len(prefix)]),
            "historicalFinalLabels":sum(x!=-100 for x in labels[:len(prefix)]),
            "literalIsOrdinary":literal_ok,"bodyCount":len(body),"attention_mask":[1]*len(ids)}



def train_features(tok,encoder,messages,max_length=512):
    # The Trainer must receive these IDs/labels; do not pass raw text to a second formatter.
    row=final_only(tok,encoder,messages,max_length)
    return {k:row[k] for k in ("input_ids","attention_mask","labels")}

def inference_ids(tok,encoder,messages,max_length=512):
    if not messages or messages[-1]["role"]!="user":
        raise ValueError("expected_user_question")
    ids=encoder.render_tokens(messages,add_generation_prompt=True,enable_thinking=False,
                              reasoning_effort="off",preserve_thinking=True)
    if len(ids)>max_length:raise ValueError("no_truncation")
    return ids
