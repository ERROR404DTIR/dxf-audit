#!/usr/bin/env python3
"""Read-only summary of ASCII DXF entities, layers and approximate bounds."""
import argparse, json, sys
from collections import Counter
from pathlib import Path

def pairs(path):
    lines=Path(path).read_text(encoding="utf-8-sig",errors="replace").splitlines()
    if len(lines)%2: raise ValueError("DXF has an unmatched group-code line")
    out=[]
    for i in range(0,len(lines),2):
        try: code=int(lines[i].strip())
        except ValueError: raise ValueError(f"invalid group code on line {i+1}")
        out.append((code,lines[i+1].strip()))
    return out

def inspect(path):
    data=pairs(path); start=None; end=None
    for i,(c,v) in enumerate(data[:-1]):
        if c==0 and v=="SECTION" and data[i+1]==(2,"ENTITIES"): start=i+2
        elif start is not None and c==0 and v=="ENDSEC": end=i; break
    if start is None or end is None: raise ValueError("ENTITIES section not found")
    records=[]; current=None
    for c,v in data[start:end]:
        if c==0:
            if current is not None: records.append(current)
            current={"type":v,"pairs":[]}
        elif current is not None: current["pairs"].append((c,v))
    if current is not None: records.append(current)
    counts=Counter(r["type"] for r in records); layers=Counter()
    xs=[]; ys=[]
    for r in records:
        p=r["pairs"]; vals={}
        for c,v in p:
            if c==8: layers[v]+=1
            if c in (10,11,12,13,20,21,22,23,40):
                try: vals.setdefault(c,[]).append(float(v))
                except ValueError: pass
        if r["type"]=="LINE":
            xs += vals.get(10,[])+vals.get(11,[]); ys += vals.get(20,[])+vals.get(21,[])
        elif r["type"] in ("CIRCLE","ARC") and vals.get(10) and vals.get(20) and vals.get(40):
            x,y,rad=vals[10][0],vals[20][0],abs(vals[40][0]); xs += [x-rad,x+rad]; ys += [y-rad,y+rad]
        elif r["type"]=="LWPOLYLINE":
            xs += vals.get(10,[]); ys += vals.get(20,[])
    bounds=None if not xs or not ys else {"min_x":min(xs),"min_y":min(ys),"max_x":max(xs),"max_y":max(ys)}
    return {"entity_count":len(records),"types":dict(counts),"layers":dict(layers),"approx_bounds":bounds}

def self_test():
    sample="0\nSECTION\n2\nENTITIES\n0\nLINE\n8\nCUT\n10\n1\n20\n2\n11\n8\n21\n9\n0\nCIRCLE\n8\nDRILL\n10\n5\n20\n5\n40\n2\n0\nENDSEC\n0\nEOF\n"
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w",suffix=".dxf") as f:
        f.write(sample); f.flush(); r=inspect(f.name)
    assert r["entity_count"]==2 and r["types"]["LINE"]==1 and r["layers"]["CUT"]==1
    print("self-test: PASS")

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("file",nargs="?"); ap.add_argument("--json",action="store_true"); ap.add_argument("--self-test",action="store_true"); a=ap.parse_args()
    if a.self_test: self_test(); return
    if not a.file: ap.error("provide an ASCII DXF file or use --self-test")
    try: r=inspect(a.file)
    except (OSError,ValueError) as e: print(f"dxf-audit: error: {e}",file=sys.stderr); raise SystemExit(2)
    if a.json: print(json.dumps(r,indent=2))
    else:
        print(f"{r['entity_count']} entities")
        for k,v in sorted(r["types"].items()): print(f"  {k:18} {v}")
        print("layers:",", ".join(f"{k} ({v})" for k,v in sorted(r["layers"].items())) or "(none)")
        print("bounds:",r["approx_bounds"] or "not available")
if __name__=="__main__": main()
