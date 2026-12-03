"""Quantify variation of a generated dataset. Usage: PYTHONPATH=. python tools/variation_report.py samples/v1"""
import json, os, sys, collections, hashlib, statistics as st
from PIL import Image

def sig(p):
    """Tag-free topology signature: sorted per-node (type, degree, valve kinds/states on incident pipes)."""
    deg = collections.Counter(); 
    for q in p["pipes"]: deg[q["a"]] += 1; deg[q["b"]] += 1
    vk = {v["tag"]: (v["kind"], bool(v.get("closed"))) for v in p["valves"]}
    nodes = sorted((e["tag"].split("-")[0], deg[e["tag"]]) for e in p["equipment"]) + sorted(("J", deg[j["tag"]]) for j in p["junctions"])
    pipes = sorted(tuple(sorted(vk[t] for t in q["valves"])) for q in p["pipes"])
    return hashlib.sha1(json.dumps([nodes, pipes]).encode()).hexdigest()

def main(d):
    plants = [json.load(open(os.path.join(d, "plants", f))) for f in sorted(os.listdir(os.path.join(d, "plants")))]
    tasks = [json.loads(l) for l in open(os.path.join(d, "tasks.jsonl"))]
    imgs = sorted({t["image"] for t in tasks}); sizes = collections.Counter(Image.open(os.path.join(d, i)).size for i in imgs)
    def dist(key): 
        v = [p[key] if key in p else 0 for p in plants]; return v
    stat = lambda v: {"min": min(v), "median": st.median(v), "max": max(v), "distinct": len(set(v))}
    m = [t["meta"] for t in tasks if t["family"] == "flow"]
    out = {"plants": len(plants), "images": len(imgs), "tasks": len(tasks),
           "distinct_topology_signatures": len({sig(p) for p in plants}),
           "equipment": stat([len(p["equipment"]) for p in plants]), "valves": stat([len(p["valves"]) for p in plants]),
           "check_valves": stat([sum(v["kind"] == "check" for v in p["valves"]) for p in plants]),
           "crossings": stat([len(p["crossings"]) for p in plants]), "junctions": stat([len(p["junctions"]) for p in plants]),
           "closed_valve_share": round(sum(bool(v.get("closed")) for p in plants for v in p["valves"]) / sum(len(p["valves"]) for p in plants), 3),
           "equipment_type_counts": dict(collections.Counter(e["tag"].split("-")[0] for p in plants for e in p["equipment"])),
           "valve_kind_counts": dict(collections.Counter(v["kind"] for p in plants for v in p["valves"])),
           "image_sizes": {f"{w}x{h}": c for (w, h), c in sizes.most_common(8)}, "distinct_image_sizes": len(sizes),
           "route_pipes_per_flow_question": stat([x["route_pipes"] for x in m]) if m else None,
           "route_crossings_per_flow_question": stat([x["route_crossings"] for x in m]) if m else None,
           "families": dict(collections.Counter(t["family"] for t in tasks))}
    print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(d, "variation_report.json"), "w"), indent=1)

main(sys.argv[1])
