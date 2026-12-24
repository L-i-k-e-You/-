"""Check fixed dual-model physical QSA row coordinates, without loading either model.
The GGUF Q8_0 row and the other publisher's BF16 row are independently read. Positive
agreement measures compatibility only: lossy Q8_0 has no unique preimage.
"""
import hashlib,json,struct
from pathlib import Path
import numpy as np
from gguf import GGUFReader,GGMLQuantizationType
from gguf.quants import dequantize, Q8_0
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"reports/ML02/D2/续研20261223"
M=ROOT/"models/merge-base/Qwen4-35B-A3B-NVFP4"
G=ROOT/"models/training-base/Qwen4-35B-A3B-UD-Q4_K_XL"
def run(full=False):
    baseline=json.loads((D/"静态核验.json").read_bytes())["mappings"]
    headers={};readers={};gt={}; hm={}
    for r in baseline:
        shard=r["hfFile"]
        if shard not in headers:
            with (M/shard).open("rb") as f:
                n=struct.unpack("<Q",f.read(8))[0];headers[shard]=(json.loads(f.read(n)),8+n)
        h,base=headers[shard];tt=h[r["target"]]; assert tt["dtype"]=="BF16" and tt["shape"]==r["hfShape"]
        hm[r["source"]]=np.memmap(M/shard,mode="r",dtype="<u2",shape=tuple(tt["shape"]),offset=base+tt["data_offsets"][0])
        src=r["ggufFile"]
        if src not in readers:
            rd=readers[src]=GGUFReader(G/src,mode="r")
            gt.update({t.name:t for t in rd.tensors if t.name in {rr["source"] for rr in baseline}})
    if full:
        rows=[]
        for r in baseline:
            name=r["source"]; t=gt[name]; h=hm[name]
            original=hashlib.sha256(); replica=hashlib.sha256(); same=blocks=values=0
            for i in range(0,h.shape[0],96):
                b=np.ascontiguousarray(t.data[i:i+96])
                x=(h[i:i+96].astype("<u4")<<16).view("<f4")
                q=Q8_0.quantize(x); assert q.shape==b.shape
                original.update(b); replica.update(q)
                same+=int(np.all(b.reshape(-1,34)==q.reshape(-1,34),axis=1).sum())
                blocks+=b.size//34; values+=x.size
            rows.append(dict(target=r["target"],scalars=values,exactQ8Blocks=same,totalQ8Blocks=blocks,
                             publishedGGUF=original.hexdigest(),fromBF16QuantizedQ8=replica.hexdigest()))
        return dict(matrices=rows,identicalTensorCount=sum(x["publishedGGUF"]==x["fromBF16QuantizedQ8"] for x in rows),
                    entireMatrixCount=len(rows),exactBlocks=sum(x["exactQ8Blocks"] for x in rows),
                    totalBlocks=sum(x["totalQ8Blocks"] for x in rows),scalars=sum(x["scalars"] for x in rows),
                    historicalOriginProven=False,activeGPU=False)
    # Frozen before comparing: Q8_0 is per 32-wide block. Allow rounding of its F16
    # scale and possible BF16 rounding at the other publisher; no fitting permutations.
    def probe(t, rows, source, other_rows, transpose=False):
        b=np.ascontiguousarray(t.data[rows]); assert t.tensor_type==GGMLQuantizationType.Q8_0
        ref=source[:,other_rows].T if transpose else source[other_rows]
        x=(ref.astype("<u4")<<16).view("<f4").copy()
        y=dequantize(b,t.tensor_type); assert x.shape==y.shape
        blocks=b.reshape(b.shape[0],-1,34); scales=blocks[...,:2].copy().view("<f2").reshape(b.shape[0],-1).astype("f4")
        tol=.52*np.repeat(abs(scales),32,axis=1)+.004*abs(x)+1e-9
        error=abs(y-x); within=float((error<=tol).mean())
        denom=float(np.linalg.norm(x)*np.linalg.norm(y))
        cos=float(np.einsum("ij,ij->",x,y))/denom if denom else None
        return dict(compared=x.size,withinBound=within,cosine=cos,accepted=bool(within>=.995 and cos is not None and cos>=.999))
    positive=[]; negative=[]
    for r in baseline:
        name=r["source"]; t=gt[name]; n=hm[name].shape[0]
        rows=sorted(set(i for i in (0,1,255,256,511,512,n-257,n-256,n-2,n-1) if 0<=i<n))
        positive.append(dict(source=name,**probe(t,rows,hm[name],rows)))
        if ".attn_q." in name:
            neg=probe(t,rows,hm[name],[i//512*512+(i%512+256)%512 for i in rows]);negative.append(dict(kind="query_gate_swap",source=name,**neg))
        if ".attn_k." in name:
            neg=probe(t,rows,hm[name.replace(".attn_k.",".attn_v.")],rows);negative.append(dict(kind="K_V_swap",source=name,**neg))
        if ".attn_output." in name and hm[name].shape[0]==hm[name].shape[1]:
            neg=probe(t,rows,hm[name],rows,True);negative.append(dict(kind="transpose",source=name,**neg))
    return dict(beforeReading="0.52 Q8 step + 0.004 abs(BF16) + 1e-9; fraction >=.995 & cosine>=.999",positive=positive,negative=negative,positiveCount=len(positive),positiveAccepted=sum(x["accepted"] for x in positive),negativeCount=len(negative),negativeRejected=sum(not x["accepted"] for x in negative),sourceHistoryProven=False,activeModelLoad=False)
if __name__=="__main__":
    import sys
    print(json.dumps(run(full=sys.argv[1:]==["--full"]),ensure_ascii=False,indent=2))
