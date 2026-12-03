"""Metrics and failure attribution for prediction files.

Misreading attribution: for each wrong yes/no answer we recompute the answer under alternative
(wrong) readings of the drawing. If the model's answer matches a misreading, that misreading is a
candidate explanation. This turns "the model got it wrong" into "the model behaved as if it ignored
check-valve direction / treated crossings as junctions / ...".
"""
from __future__ import annotations

import json
import math
import os
from collections import Counter, defaultdict

from . import solver
from .generator import OPP, Plant

YESNO_FLOW = ("flow", "whatif", "pair_state", "pair_check")


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - r) / d, 3), round((c + r) / d, 3))


# ---------------- alternative readings ----------------
def _variant(plant: Plant, name: str) -> Plant:
    d = plant.to_dict()
    if name == "ignores_valve_state":
        for v in d["valves"]:
            v["closed"] = False
    elif name == "reverses_check_valves":
        for v in d["valves"]:
            if v["kind"] == "check":
                v["flow_dir"] = OPP[v["flow_dir"]]
    elif name == "ignores_check_direction":
        for v in d["valves"]:
            if v["kind"] == "check":
                v["kind"] = "gate"; v["closed"] = False
    elif name == "crossings_as_junctions":
        p = Plant.from_dict(d)
        for k, c in enumerate(list(p.crossings)):
            p = _join(p, c, f"JX{k}")
        return p
    return Plant.from_dict(d)


def _join(p: Plant, cell, jt):
    from .generator import Junction, Pipe
    m = Plant.from_dict(p.to_dict())
    m.junctions.append(Junction(tag=jt, x=cell[0], y=cell[1]))
    vm = {v.tag: v for v in m.valves}
    new = []
    for q in m.pipes:
        if cell not in q.cells[1:-1]:
            new.append(q); continue
        i = q.cells.index(cell)
        a = Pipe(idx=0, a=q.a, b=jt, cells=q.cells[:i + 1], a_dir=q.a_dir)
        b = Pipe(idx=0, a=jt, b=q.b, cells=q.cells[i:], b_dir=q.b_dir)
        for t in q.valves:
            (a if q.cells.index(vm[t].cell) < i else b).valves.append(t)
        new += [a, b]
    for k, q in enumerate(new):
        q.idx = k
        for t in q.valves:
            vm[t].pipe = k
    m.pipes = new
    return m


VARIANTS = ("ignores_valve_state", "ignores_check_direction", "reverses_check_valves", "crossings_as_junctions")


def _answer(plant, task):
    f, m = task["family"], task["meta"]
    if f in ("flow", "pair_state", "pair_check"):
        return "yes" if solver.can_flow(plant, m["a"], m["b"]) else "no"
    if f == "whatif":
        return "yes" if solver.can_flow(plant, m["a"], m["b"], {m["v"]: True}) else "no"
    if f == "isolated":
        return "yes" if solver.isolated(plant, m["a"], m["b"]) else "no"
    return None


def attribute(task, pred, plant_for_image):
    """List misreadings under which `pred` would have been the right answer."""
    out = []
    f = task["family"]
    if f in YESNO_FLOW:
        for name in VARIANTS:
            alt = _variant(plant_for_image, name)
            if _answer(alt, task) == pred:
                out.append(name)
    if f == "isolated":
        a, b = task["meta"]["a"], task["meta"]["b"]
        p = plant_for_image
        treat_check = not solver.can_flow(p, a, b) and not solver.can_flow(p, b, a)
        if ("yes" if treat_check else "no") == pred:
            out.append("check_valve_counted_as_isolation")
        for name in ("ignores_valve_state", "crossings_as_junctions"):
            if _answer(_variant(p, name), task) == pred:
                out.append(name)
    return out


# ---------------- metrics ----------------
def load_plant_for_image(tasks_dir, task, cache={}):
    """The plant drawn in this task's image (twins are re-derived from the base plant + the changed valve)."""
    seed = task["plant_seed"]
    key = (tasks_dir, task["image"])
    if key in cache:
        return cache[key]
    p = Plant.from_dict(json.load(open(os.path.join(tasks_dir, "plants", f"plant_{seed:05d}.json"))))
    m = task["meta"]
    if m.get("pair_role") == "twin" and task["family"] != "pair_legend":   # legend twins share the SAME pixels
        vt = m["changed_valve"]
        p = p.with_check_flipped(vt) if task["family"] == "pair_check" else p.with_valve_states({vt: not p.valve(vt).closed})
    cache[key] = p
    return p


def metrics(preds, tasks_by_id, tasks_dir=None):
    rep = {}
    fam = defaultdict(list)
    for p in preds:
        fam[p["family"]].append(p)
    rep["n_predictions"] = len(preds)
    rep["parse_rate"] = round(sum(p["parsed"] for p in preds) / max(1, len(preds)), 3)
    rep["errors"] = sum(1 for p in preds if p.get("error"))
    per = {}
    for f, ps in sorted(fam.items()):
        k = sum(p["correct"] for p in ps)
        d = {"n": len(ps), "accuracy": round(k / len(ps), 3), "ci95": wilson(k, len(ps))}
        if tasks_by_id[ps[0]["id"]]["answer_format"] == "yesno":
            recs = []
            for cls in ("yes", "no"):
                sub = [p for p in ps if p["gold"] == cls]
                if sub:
                    recs.append(sum(p["correct"] for p in sub) / len(sub))
            d["balanced_accuracy"] = round(sum(recs) / len(recs), 3) if recs else None
            d["pred_yes_rate"] = round(sum(p["pred"] == "yes" for p in ps) / len(ps), 3)
        else:
            d["mean_jaccard"] = round(sum(p.get("jaccard", 0) for p in ps) / len(ps), 3)
        per[f] = d
    rep["by_family"] = per
    accs = [d["accuracy"] for d in per.values()]
    rep["macro_accuracy"] = round(sum(accs) / len(accs), 3) if accs else None

    # minimal pairs: both twins right; and "image-insensitive" (same answer to both twins)
    pairs = defaultdict(dict)
    for p in preds:
        m = tasks_by_id[p["id"]]["meta"]
        if "pair_id" in m and p["repeat"] == 0:
            pairs[(p["family"], m["pair_id"])][m["pair_role"]] = p
    pr = {}
    for kind in ("pair_state", "pair_check", "pair_dbb", "pair_legend"):
        full = [v for (k, _), v in pairs.items() if k == kind and len(v) == 2]
        if full:
            both = sum(v["base"]["correct"] and v["twin"]["correct"] for v in full)
            same = sum(v["base"]["pred"] == v["twin"]["pred"] for v in full)
            pr[kind] = {"pairs": len(full), "pair_accuracy": round(both / len(full), 3),
                        "ci95": wilson(both, len(full)), "image_insensitive_rate": round(same / len(full), 3)}
    rep["minimal_pairs"] = pr

    # difficulty factors
    def bucket(name, fn):
        out = defaultdict(lambda: [0, 0])
        for p in preds:
            t = tasks_by_id[p["id"]]
            if t["answer_format"] != "yesno":
                continue
            b = fn(t["meta"])
            if b is None:
                continue
            out[b][0] += p["correct"]; out[b][1] += 1
        return {k: {"n": n, "accuracy": round(c / n, 3)} for k, (c, n) in sorted(out.items())}

    rep["by_route_crossings"] = bucket("x", lambda m: None if m.get("route_crossings") is None else
                                       ("0" if m["route_crossings"] == 0 else "1-2" if m["route_crossings"] <= 2 else "3+"))
    rep["by_check_valves_in_plant"] = bucket("c", lambda m: "0" if m["n_check"] == 0 else "1+")
    rep["by_plant_size"] = bucket("s", lambda m: "4-5" if m["n_equipment"] <= 5 else "6-7" if m["n_equipment"] <= 7 else "8+")

    # repeat consistency
    reps = defaultdict(list)
    for p in preds:
        reps[p["id"]].append(json.dumps(p["pred"]))
    multi = [v for v in reps.values() if len(v) > 1]
    if multi:
        rep["repeat_agreement"] = round(sum(len(set(v)) == 1 for v in multi) / len(multi), 3)

    lat = [p["latency_s"] for p in preds if p.get("latency_s") is not None]
    rep["mean_latency_s"] = round(sum(lat) / len(lat), 3) if lat else None

    # misreading attribution
    if tasks_dir:
        attr, wrong_yesno = Counter(), 0
        for p in preds:
            t = tasks_by_id[p["id"]]
            if p["correct"] or not p["parsed"] or t["answer_format"] != "yesno":
                continue
            wrong_yesno += 1
            if t["family"] == "pair_legend":      # image-only attribution does not apply: the legend is the variable
                if t["meta"]["pair_role"] == "twin":
                    attr["ignores_flipped_legend"] += 1      # answered as under the standard legend
                continue
            for name in attribute(t, p["pred"], load_plant_for_image(tasks_dir, t)):
                attr[name] += 1
        rep["misreading_attribution"] = {"wrong_yesno": wrong_yesno, "explained_by": dict(attr.most_common())}
    return rep


def to_markdown(name, rep):
    L = [f"## {name}", "", f"predictions: {rep['n_predictions']} · parse rate {rep['parse_rate']} · "
         f"API errors {rep['errors']} · macro accuracy **{rep['macro_accuracy']}**", "",
         "| family | n | accuracy (95% CI) | balanced acc | yes-rate / Jaccard |", "|---|---|---|---|---|"]
    for f, d in rep["by_family"].items():
        L.append(f"| {f} | {d['n']} | {d['accuracy']} ({d['ci95'][0]}–{d['ci95'][1]}) | "
                 f"{d.get('balanced_accuracy', '')} | {d.get('pred_yes_rate', d.get('mean_jaccard', ''))} |")
    if rep["minimal_pairs"]:
        L += ["", "| minimal pairs | pairs | both correct | image-insensitive |", "|---|---|---|---|"]
        for k, d in rep["minimal_pairs"].items():
            L.append(f"| {k} | {d['pairs']} | {d['pair_accuracy']} | {d['image_insensitive_rate']} |")
    for key in ("by_route_crossings", "by_check_valves_in_plant", "by_plant_size"):
        L += ["", f"{key}: " + ", ".join(f"{k}: {v['accuracy']} (n={v['n']})" for k, v in rep[key].items())]
    if "misreading_attribution" in rep:
        ma = rep["misreading_attribution"]
        L += ["", f"misreading attribution over {ma['wrong_yesno']} wrong yes/no answers: "
              + (", ".join(f"{k} {v}" for k, v in ma["explained_by"].items()) or "none")]
    if "repeat_agreement" in rep:
        L += ["", f"repeat agreement: {rep['repeat_agreement']}"]
    return "\n".join(L) + "\n"
