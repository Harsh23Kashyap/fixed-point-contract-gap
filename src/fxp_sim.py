"""Exact bit-level simulation of the 3-tap filter and the four bounds compared in this study.

All arithmetic is on integers. An error value is returned as a Fraction: (ideal output) minus (fixed-point output),
where the ideal output uses the real decimal coefficients and the actual input words.
"""
from fractions import Fraction
from math import gcd

import numpy as np

from fxp_contracts import FilterConfig, ideal_add, ideal_mult, lattice_truncation_bound, quantize_coef, truncation_bound


def _shift_floor(values: np.ndarray, from_f: int, to_f: int) -> np.ndarray:
    """Re-express integer numerators on a 2**-from_f grid on a 2**-to_f grid, truncating toward zero."""
    if to_f >= from_f:
        return values << (to_f - from_f)
    return values >> (from_f - to_f)


def _check_range(values: np.ndarray, fmt, what: str) -> None:
    if values.size and int(values.max()) > 2**fmt.n - 1:
        raise OverflowError(f"{what} exceeds its format {fmt}")


def products(cfg: FilterConfig):
    """Per tap: stored product numerators on the prod grid for every input word, plus the coefficient numerators."""
    words = np.arange(2**cfg.x.n, dtype=np.int64)
    out, nums = [], []
    for dec in cfg.coefs:
        num, _, _ = quantize_coef(dec, cfg.c)
        prod = _shift_floor(words * num, cfg.x.f + cfg.c.f, cfg.prod.f)
        _check_range(prod, cfg.prod, "product")
        out.append(prod)
        nums.append(num)
    return words, out, nums


def _scale(cfg: FilterConfig):
    """Common denominator for exact error numerators: lcm of coefficient denominators times 2**F."""
    q = 1
    for dec in cfg.coefs:
        d = Fraction(dec).denominator
        q = q * d // gcd(q, d)
    big_f = max(cfg.x.f, cfg.prod.f, cfg.acc.f)
    return q, big_f


def output_words(cfg: FilterConfig, p1: np.ndarray, p2: np.ndarray, p3: np.ndarray) -> np.ndarray:
    """Adder chain on broadcast product arrays: add_out1 = trunc(p1 + p2), add_out2 = trunc(add_out1 + p3)."""
    s1 = _shift_floor(p1 + p2, cfg.prod.f, cfg.acc.f)
    _check_range(s1, cfg.acc, "add_out1")
    f2 = max(cfg.acc.f, cfg.prod.f)
    s2 = _shift_floor((s1 << (f2 - cfg.acc.f)) + (p3 << (f2 - cfg.prod.f)), f2, cfg.acc.f)
    _check_range(s2, cfg.acc, "add_out2")
    return s2


def error_grid(cfg: FilterConfig):
    """Exact error numerators over every input triple, shape (N, N, N), with their common denominator."""
    words, (p1, p2, p3), _ = products(cfg)
    q, big_f = _scale(cfg)
    ks = [int(Fraction(dec) * q) for dec in cfg.coefs]
    y = output_words(cfg, p1[:, None, None], p2[None, :, None], p3[None, None, :])
    ideal = sum(k * (w << (big_f - cfg.x.f)) for k, w in zip(ks, (words[:, None, None], words[None, :, None], words[None, None, :])))
    err = ideal - q * (y << (big_f - cfg.acc.f))
    return err, q * 2**big_f


def exhaustive_max(cfg: FilterConfig, increasing_only: bool = False):
    """Largest error over all input triples, or only over strictly increasing ones (the released notebook's loop)."""
    err, denom = error_grid(cfg)
    n = err.shape[0]
    if increasing_only:
        i, j, k = np.ogrid[:n, :n, :n]
        err = np.where((i < j) & (j < k), err, np.iinfo(np.int64).min)
    flat = int(np.argmax(err))
    idx = np.unravel_index(flat, err.shape)
    visited = int(n * (n - 1) * (n - 2) // 6) if increasing_only else int(err.size)
    word_value = lambda w: Fraction(int(w), 2**cfg.x.f)
    return {
        "max_error": Fraction(int(err.flat[flat]), denom),
        "argmax_inputs": [str(word_value(w)) for w in idx],
        "triples_visited": visited,
        "min_error": Fraction(int(err.min()), denom) if not increasing_only else None,
    }


def per_operation_maxima(cfg: FilterConfig):
    """Exact worst error of each operation over its own input grid only (no knowledge of other operations)."""
    words, prods, _ = products(cfg)
    mult = []
    for dec, prod in zip(cfg.coefs, prods):
        ideal = Fraction(dec)
        g = max(cfg.x.f, cfg.prod.f)
        num = ideal.numerator * (words << (g - cfg.x.f)) - ideal.denominator * (prod << (g - cfg.prod.f))
        mult.append(Fraction(int(num.max()), ideal.denominator * 2**g))
    s1 = cfg.prod.f - cfg.acc.f
    reach1 = int(prods[0].max() + prods[1].max())
    add1 = Fraction(min(2**s1 - 1, reach1), 2**cfg.prod.f) if s1 > 0 else Fraction(0)
    f2 = max(cfg.acc.f, cfg.prod.f)
    s2 = f2 - cfg.acc.f
    add2 = Fraction(min(2**s2 - 1, int(prods[2].max()) << (f2 - cfg.prod.f)), 2**f2) if s2 > 0 else Fraction(0)
    return {"mult": mult, "add": [add1, add2], "total": sum(mult) + add1 + add2}


def closed_form_bound(cfg: FilterConfig, lattice: bool = False) -> Fraction:
    """Sum of the contract constants: coefficient error at the largest input plus each truncation constant."""
    total = Fraction(0)
    for dec in cfg.coefs:
        num, _, err = quantize_coef(dec, cfg.c)
        trunc = (lattice_truncation_bound(cfg.x, num, cfg.c, cfg.prod) if lattice
                 else truncation_bound(ideal_mult(cfg.x, cfg.c), cfg.prod))
        total += err * cfg.x.max_value + trunc
    total += truncation_bound(ideal_add(cfg.prod, cfg.prod), cfg.acc)
    total += truncation_bound(ideal_add(cfg.acc, cfg.prod), cfg.acc)
    return total


def decompose(b_pacti: float, b_lattice: float, b_tap: Fraction, e_max: Fraction) -> dict:
    """Split the gap B_P - E into lattice, within-operation and cross-operation parts and their shares."""
    gap = b_pacti - float(e_max)
    parts = {
        "gap": gap,
        "lattice_slack": b_pacti - b_lattice,
        "within_op_slack": b_lattice - float(b_tap),
        "cross_op_slack": float(b_tap - e_max),
    }
    for k in ("lattice_slack", "within_op_slack", "cross_op_slack"):
        parts[k.replace("slack", "share")] = parts[k] / gap if gap > 0 else None
    return parts
