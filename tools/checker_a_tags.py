"""Tag-reading check of checker A alone: parsed valve/equipment tags vs the plant file (ground truth), one row per image.
Usage: PYTHONPATH=. python tools/checker_a_tags.py samples_dir out.json [workers]"""
import json, os, sys, glob
from multiprocessing import Pool
from isofactory.verify_raster import RasterPlant

def one(a):
    d, img, pal = a
    seed = int(os.path.basename(img).split("_")[1].split(".")[0].split("-")[0])
    plant = json.load(open(os.path.join(d, "plants", f"plant_{seed}.json")))
    tv = sorted(v["tag"] for v in plant["valves"]); te = sorted(e["tag"] for e in plant["equipment"])
    try:
        r = RasterPlant(os.path.join(d, img), pal); pv, pe = sorted(r.valves), sorted(r.equipment)
    except Exception as e:
        return {"image": img, "err": str(e)}
    return {"image": img, "palette": pal, "valve_ok": pv == tv, "equip_ok": pe == te,
            "valve_extra": sorted(set(pv) - set(tv)), "valve_missing": sorted(set(tv) - set(pv)),
            "equip_extra": sorted(set(pe) - set(te)), "equip_missing": sorted(set(te) - set(pe))}

if __name__ == "__main__":
    d, out = sys.argv[1], sys.argv[2]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    seen = {}
    for l in open(os.path.join(d, "tasks.jsonl")):
        t = json.loads(l); seen.setdefault(t["image"], t["palette"])
    # twins share a plant; one-symbol twins have different valve states but the same tags, so every image is checked
    with Pool(w) as p: rows = p.map(one, [(d, i, pal) for i, pal in seen.items()])
    json.dump(rows, open(out, "w"), indent=0)
    bad = [r for r in rows if "err" in r or not (r["valve_ok"] and r["equip_ok"])]
    print("images", len(rows), "tag sets exactly right", len(rows) - len(bad)); [print(r) for r in bad]
