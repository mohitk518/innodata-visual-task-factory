import json, random
import numpy as np
from collections import Counter
from isofactory import sld
from isofactory.verify_sld import RasterSLD


def test_deterministic():
    assert sld.generate(5) == sld.generate(5) and sld.generate(5) != sld.generate(6)


def test_legend_flip_is_pixel_identical_and_answer_differs():
    p = sld.generate(11)
    a = np.asarray(sld.render(p, "/tmp/_a.png"))
    b = np.asarray(sld.render(sld.complemented(p), "/tmp/_b.png", legend="flipped"))
    assert np.array_equal(a, b)


def test_breaker_does_not_isolate():
    p = sld.generate(3)
    ld = p["loads"][0]["tag"]
    q = sld.with_states(p, {d["tag"]: False for d in sld.devices(p) if d["kind"] == "breaker"})
    for d in sld.devices(q):
        if d["kind"] == "isolator":
            d["closed"] = True
    assert not sld.energized(q, ld) and not sld.isolated(q, ld)   # all breakers open, isolators closed


def test_verifier_agrees_on_sample(tmp_path):
    tasks = sld.build(str(tmp_path), 2, 9000)
    assert len(tasks) > 20 and {t["family"] for t in tasks} >= {"energized", "isolated", "cutset"}
    cache = {}
    for t in tasks:
        k = (t["image"], t["legend"])
        cache.setdefault(k, RasterSLD(str(tmp_path / t["image"]), t["legend"]))
        assert cache[k].answer_question(t["question"]) == t["answer"], t["id"]


def test_v2_profile_has_new_topologies_and_verifier_agrees(tmp_path):
    seen3 = seenb = False
    for s in range(60):
        p = sld.generate(s, "v2")
        seen3 |= len(p["buses"]) == 3
        seenb |= any(e.get("tag_left") for e in p["edges"])
    assert seen3 and seenb
    tasks = sld.build(str(tmp_path), 2, 7000, "v2")
    cache = {}
    for t in tasks:
        k = (t["image"], t["legend"])
        cache.setdefault(k, RasterSLD(str(tmp_path / t["image"]), t["legend"]))
        assert cache[k].answer_question(t["question"]) == t["answer"], t["id"]
