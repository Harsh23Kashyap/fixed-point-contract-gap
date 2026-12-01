import itertools
import os
import sys
from fractions import Fraction

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from fxp_contracts import (PAPER_FILTER, TWO_ADDER, FilterConfig, Fmt, compose_filter, ideal_add, ideal_mult,  # noqa: E402
                           lattice_truncation_bound, quantize_coef, single_var_bound, truncation_bound,
                           two_adder_system, word_length_search)
from fxp_sim import closed_form_bound, decompose, exhaustive_max, per_operation_maxima  # noqa: E402


def test_formats_and_constants_match_the_paper_examples():
    assert Fmt(5, 2).max_value == Fraction(31, 8)
    assert ideal_add(Fmt(7, 3), Fmt(5, 2)) == Fmt(8, 4)
    assert ideal_add(Fmt(5, 2), Fmt(5, 3)) == Fmt(7, 4)
    assert ideal_mult(Fmt(7, 3), Fmt(5, 2)) == Fmt(12, 5)
    assert truncation_bound(Fmt(8, 4), Fmt(5, 3)) == Fraction(3, 16)
    assert truncation_bound(Fmt(12, 5), Fmt(5, 3)) == Fraction(31, 128)
    assert truncation_bound(Fmt(4, 1), Fmt(6, 1)) == 0


@pytest.mark.parametrize("num", range(0, 64))
def test_lattice_bound_is_the_reachable_residual(num):
    x, c, out = Fmt(6, 0), Fmt(6, 0), Fmt(6, 0)
    worst = max((a * num) % 2**6 for a in range(2**6))
    assert lattice_truncation_bound(x, num, c, out) == Fraction(worst, 2**12)
    assert lattice_truncation_bound(x, num, c, out) <= truncation_bound(ideal_mult(x, c), out)


def _brute_force(cfg):
    """Independent pure-Fraction simulation of the same pipeline."""
    def cut(v, f):
        return Fraction(int(v * 2**f), 2**f)
    coefs = [Fraction(d) for d in cfg.coefs]
    stored = [quantize_coef(d, cfg.c)[1] for d in cfg.coefs]
    best = None
    for words in itertools.product(range(2**cfg.x.n), repeat=3):
        xs = [Fraction(w, 2**cfg.x.f) for w in words]
        z = [cut(s * x, cfg.prod.f) for s, x in zip(stored, xs)]
        y = cut(cut(z[0] + z[1], cfg.acc.f) + z[2], cfg.acc.f)
        err = sum(c * x for c, x in zip(coefs, xs)) - y
        best = err if best is None or err > best else best
    return best


@pytest.mark.parametrize("cfg", [
    FilterConfig(("0.3", "0.25", "0.33"), Fmt(3, 0), Fmt(4, 0), Fmt(5, 0), Fmt(4, 0)),
    FilterConfig(("0.11", "0.47", "0.2"), Fmt(3, 0), Fmt(5, 0), Fmt(5, 0), Fmt(3, 0)),
    FilterConfig(("0.5", "0.125", "0.3"), Fmt(4, 0), Fmt(3, 0), Fmt(4, 0), Fmt(4, 0)),
])
def test_exhaustive_max_matches_an_independent_simulation(cfg):
    assert exhaustive_max(cfg)["max_error"] == _brute_force(cfg)
    ops = per_operation_maxima(cfg)
    assert ops["total"] >= exhaustive_max(cfg)["max_error"]
    assert closed_form_bound(cfg) >= closed_form_bound(cfg, lattice=True) >= ops["total"]


def test_paper_filter_numbers():
    full = exhaustive_max(PAPER_FILTER)
    replay = exhaustive_max(PAPER_FILTER, increasing_only=True)
    assert full["triples_visited"] == 262144 and replay["triples_visited"] == 41664
    assert full["max_error"] == Fraction(11, 160) == replay["max_error"]
    assert full["min_error"] >= 0
    assert closed_form_bound(PAPER_FILTER) == Fraction(315, 4096)
    b, v, _ = compose_filter(PAPER_FILTER)
    assert abs(b - 315 / 4096) < 1e-12 and abs(v - 0.95361328125) < 1e-12


def test_separable_filter_has_no_cross_operation_slack():
    cfg = FilterConfig(("0.13", "0.35", "0.42"), Fmt(5, 0), Fmt(6, 0), Fmt(7, 0), Fmt(7, 0))
    assert per_operation_maxima(cfg)["total"] == exhaustive_max(cfg)["max_error"]


def test_decompose_parts_add_up():
    parts = decompose(0.08, 0.075, Fraction(7, 100), Fraction(6, 100))
    assert abs(parts["lattice_slack"] + parts["within_op_slack"] + parts["cross_op_slack"] - parts["gap"]) < 1e-15
    assert abs(parts["cross_op_share"] - 0.5) < 1e-12
    assert decompose(0.05, 0.05, Fraction(1, 20), Fraction(1, 20))["cross_op_share"] is None


def test_two_adder_example():
    unbounded = {k: TWO_ADDER[f].max_value for k, f in (("p1", "x1"), ("p2", "x2"), ("p4", "x4"))}
    with pytest.raises(ValueError):
        two_adder_system(unbounded)
    bounds = {"p1": Fraction(2), "p2": Fraction(15, 4), "p4": Fraction(1, 16)}
    system = two_adder_system(bounds)
    assert abs(single_var_bound(system, "p5_a") - 5.8125) < 1e-9
    assert abs(single_var_bound(system, "p5_e") - 0.1875) < 1e-9
    assert word_length_search(bounds)[0] == 6
