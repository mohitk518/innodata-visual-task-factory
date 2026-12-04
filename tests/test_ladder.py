import hashlib, json
from isofactory import ladder
from isofactory.verify_ladder import RasterLadder


def _png(plant, tmp_path, name, legend="standard"):
    p = tmp_path / name
    ladder.render(plant, str(p), legend)
    return p


def test_deterministic(tmp_path):
    a, b = ladder.generate(7001), ladder.generate(7001)
    assert a == b
    assert hashlib.md5(_png(a, tmp_path, "a.png").read_bytes()).hexdigest() == hashlib.md5(_png(b, tmp_path, "b.png").read_bytes()).hexdigest()


def test_legend_flip_same_pixels_different_answers(tmp_path):
    for seed in range(7000, 7010):
        plant = ladder.generate(seed)
        coils = [r["coil"] for r in plant["rungs"]]
        if any(ladder.evaluate(plant)[c] != ladder.evaluate(plant, True)[c] for c in coils):
            p = _png(plant, tmp_path, "x.png")
            c = next(c for c in coils if ladder.evaluate(plant)[c] != ladder.evaluate(plant, True)[c])
            std = RasterLadder(str(p), "standard").evaluate()[c]
            flp = RasterLadder(str(p), "flipped").evaluate()[c]
            assert std != flp and std == ladder.evaluate(plant)[c] and flp == ladder.evaluate(plant, True)[c]
            return
    raise AssertionError("no legend-sensitive plant found")


def test_checker_agrees_with_solver(tmp_path):
    for seed in (7002, 7003, 7004):
        plant = ladder.generate(seed)
        chk = RasterLadder(str(_png(plant, tmp_path, f"{seed}.png")), "standard")
        assert chk.evaluate() == ladder.evaluate(plant)
        for r in plant["rungs"]:
            q = ladder.TEMPLATES["flipset"].format(coil=r["coil"], inp=None)
            assert chk.answer_question(q) == ladder.answer(plant, "flipset", r["coil"])
