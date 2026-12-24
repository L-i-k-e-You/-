"""ML02 D2: metadata-only comparison and synthetic controls. No model/runtime imports.
Run with isolated Python (-I -B). Outputs JSON to stdout only; neither downloads nor writes.
"""
import hashlib
import json
import os
import stat
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "models"
SHA = lambda b: hashlib.sha256(b).hexdigest()
REV_G = "3260a77d6f04ad2a5b227b1915b6a1d148140fad"
REV_N = "b5e5f103d0413640b83981af5b9cb932fd0e6d53"
PUB_HASH = "d98cf833e6f1df0dc5c404398b474c0e7daf63def04eff10b0906bb4d460be33"
LAYERS = range(3, 40, 4)
# HF logical (out,in); GGUF directory records the contiguous input dimension first.
PROJ = {"q": ("q", 8192, 2048), "k": ("k", 512, 2048),
        "v": ("v", 512, 2048), "o": ("output", 2048, 4096)}
SPECIAL = {248044: "<|endoftext|>", 248045: "<|im_start|>", 248046: "<|im_end|>",
           248068: "<think>", 248069: "</think>"}


def require(ok, name):
    if not ok:
        raise ValueError(name)


def exact(p):
    p = Path(p)
    for part in [p, *p.parents]:
        s = part.lstat()
        require(not (getattr(s, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT), "link")
        if part == p:
            require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, "file")
        if part == ROOT:
            break
    require(p.is_relative_to(ROOT), "root")
    return p


def gguf_header(p):
    names = {f"blk.{i}.attn_{key}.weight" for i in LAYERS for key, _, _ in PROJ.values()}
    types = {0:1, 1:1, 2:2, 3:2, 4:4, 5:4, 6:4, 7:1, 10:8, 11:8, 12:8}
    meta, rows = {}, {}
    with exact(p).open("rb") as f:
        def u(fmt):
            return struct.unpack(fmt, f.read(struct.calcsize(fmt)))[0]
        def string(take=True):
            size = u("<Q")
            require(size <= 64 * 1024 * 1024, "gguf_string")
            if take:
                return f.read(size)
            f.seek(size, os.SEEK_CUR)
        require(f.read(4) == b"GGUF" and u("<I") == 3, "gguf_version")
        nt, nk = u("<Q"), u("<Q")
        require(nt < 200000 and nk < 10000, "gguf_directory")
        for _ in range(nk):
            k, t = string().decode(), u("<I")
            if t == 8:
                take = k in ("tokenizer.chat_template", "tokenizer.ggml.model", "general.architecture")
                val = string(take)
                if take:
                    meta[k] = ({"bytes":len(val), "sha256":SHA(val)} if "template" in k else val.decode())
            elif t == 9:
                st, n = u("<I"), u("<Q")
                require(n < 10000000, "gguf_array")
                if st == 8:
                    for i in range(n):
                        take = k == "tokenizer.ggml.tokens" and i in SPECIAL
                        v = string(take)
                        if take:
                            meta.setdefault("tokens", {})[i] = v.decode()
                else:
                    f.seek(types[st]*n, os.SEEK_CUR)
            else:
                f.seek(types[t], os.SEEK_CUR)
        for _ in range(nt):
            name, nd = string().decode(), u("<I")
            require(1 <= nd <= 4, "gguf_dimensions")
            dims = [u("<Q") for _ in range(nd)]
            typ = u("<I")
            f.seek(8, os.SEEK_CUR)
            if name in names:
                require(name not in rows, "duplicate_gguf")
                rows[name] = (dims, typ, p.name)
    return rows, meta


def synthetic():
    # Hand-authored asymmetric, rank-1 matrix oracle. Values are NOT real weights.
    # Rows are [query,gate] per head in the two-head miniature.
    expected = {"Q":[[2,6],[4,12],[6,18],[8,24]], "K":[[5,10]], "V":[[7,21]], "O":[[8,4]]}
    factors = {"Q":([1,2,3,4],[2,6]), "K":([5],[1,2]), "V":([7],[1,3]), "O":([4],[2,1])}
    got = {k:[[b*a for a in A] for b in B] for k,(B,A) in factors.items()}
    require(got == expected, "known_delta")
    require((got | {"K":got["V"], "V":got["K"]}) != expected, "kv_swap")
    require((got | {"Q":[got["Q"][i] for i in [1,0,3,2]]}) != expected, "qgate_swap")
    require((got | {"Q":[[0,0]]*4}) != expected, "missing_delta")
    baseline = [[17,19],[23,29]]
    zero_merge = [[baseline[i][j]+b*a for j,a in enumerate([3,5])] for i,b in enumerate([0,0])]
    require(zero_merge == [[17,19],[23,29]], "zero_delta")
    # Synthetic position oracle ONLY, not evidence for actual tokenizer/Trainer loss.
    # history includes an earlier assistant answer and an ordinary literal-word segment.
    ids = [10, 11, 20, 21, 30, 31, 32, 40, 41, 51, 52, 99, 13, 0]
    target_positions = [9,10,11]
    labels = [t if i in target_positions else -100 for i,t in enumerate(ids)]
    observed = [(i-1,t) for i,t in enumerate(labels) if t != -100]
    require(observed == [(8,51),(9,52),(10,99)], "first_end_positions")
    require([(i,t) for i,t in enumerate(labels) if t != -100] != observed, "no_shift")
    require([(i-2,t) for i,t in enumerate(labels) if t != -100] != observed, "double_shift")
    return {"knownRankOne":True,"rejectKVSwap":True,"rejectQueryGateSwap":True,
            "rejectDroppedUpdate":True,"zeroDelta":True,"syntheticFinalOnlyShift":True,
            "rejectMissingOrDoubleShift":True,"actualTrainerLossObserved":False}


def run():
    pub = exact(ROOT/"reports/ML02/D2/公开元数据.json").read_bytes()
    require(SHA(pub)==PUB_HASH, "public_manifest")
    _,g,n = json.loads(pub)["repos"]
    require((g["revision"],n["revision"])==(REV_G,REV_N), "revision")
    gp = DATA/"training-base/Qwen4-35B-A3B-UD-Q4_K_XL"
    np = DATA/"merge-base/Qwen4-35B-A3B-NVFP4"
    ggrows, metadata = {}, []
    gfiles = {k:v for k,v in g["files"].items() if k.endswith(".gguf")}
    require(len(gfiles)==2 and len(n["files"])==36, "file_count")
    for k,v in gfiles.items():
        p = exact(gp/Path(k).name)
        require(p.stat().st_size==v["bytes"], "gguf_length")
        rows, m = gguf_header(p)
        require(not ggrows.keys() & rows.keys(), "duplicate_gguf_split")
        ggrows.update(rows)
        metadata.append(m)
    for rel,v in n["files"].items():
        require(exact(np/rel).stat().st_size == v["bytes"], "nv_file_size")
    ind = json.loads(exact(np/"model.safetensors.index.json").read_bytes())["weight_map"]
    wanted, heads, mapping = {}, {}, []
    for i in LAYERS:
        for k,(role,outdim,indim) in PROJ.items():
            key = f"model.language_model.layers.{i}.self_attn.{k}_proj.weight"
            wanted[key] = (f"blk.{i}.attn_{role}.weight", [outdim,indim],ind[key])
    for name in sorted({v[2] for v in wanted.values()}):
        with exact(np/name).open("rb") as f:
            size = struct.unpack("<Q",f.read(8))[0]
            require(size <= 32*1024*1024, "safe_header_size")
            h = json.loads(f.read(size))
            heads[name] = {k:h[k] for k,v in wanted.items() if v[2]==name}
    for key,(src,shape,name) in wanted.items():
        header = heads[name][key]
        gd,typ,split = ggrows[src]
        size = 2*shape[0]*shape[1]
        a,b = header["data_offsets"]
        require(gd == shape[::-1] and header["dtype"]=="BF16" and header["shape"]==shape
                and b-a==size,"metadata_coordinate")
        mapping.append(dict(target=key,source=src,hfShape=shape,ggufShape=gd,ggufTypeId=typ,
                            ggufFile=split,hfFile=name,hfDtype="BF16",tensorBytes=size))
    require(len(mapping)==len(ggrows)==40, "target_count")
    native = json.loads(exact(np/"tokenizer_config.json").read_bytes())["added_tokens_decoder"]
    compat = json.loads(exact(np/"tokenizer-compat/tokenizer.json").read_bytes())
    idmap = {e["id"]:e["content"] for e in compat["added_tokens"]}
    gm = next(m for m in metadata if m.get("tokens"))
    for i,s in SPECIAL.items():
        require(native[str(i)]["content"]==idmap[i]==gm["tokens"][i]==s, "token_id")
    template = exact(np/"tokenizer-compat/chat_template.jinja").read_bytes()
    gt = gm["tokenizer.chat_template"]
    inputbytes = sum(v["bytes"] for v in gfiles.values()) + sum(v["bytes"] for v in n["files"].values())
    return dict(readOnly=True, pinnedMetadataSHA256=PUB_HASH, revisions=[REV_G,REV_N],inputsBySize=38,
                inputBytes=inputbytes, targetCount=len(mapping),bf16TargetBytes=sum(m["tensorBytes"] for m in mapping),
                mappings=mapping, sameLogicalRoleAndDimensions=True, rawCoordinateVerified=False,
                commonUpstreamVerified=False, templateGGUF=gt, templateRadixArk={"bytes":len(template),"sha256":SHA(template)},
                fiveMetadataIDsAgree=True,tokenIDs=SPECIAL,actualTokensVerified=False,synthetic=synthetic(),
                realModelCalls=0, technicalAcceptance=None)


if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
