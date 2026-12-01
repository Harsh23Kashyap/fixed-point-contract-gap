"""Fixed-point operation contracts in the form of Pacti case study 5.4, rebuilt from the paper's equations.

Every signal is unsigned and every cut is a truncation toward zero, as in the paper. A signal x becomes two
contract variables: x_a, an upper bound on its value, and x_e, an upper bound on ideal minus actual.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import gcd

from pacti.contracts import PolyhedralIoContract


@dataclass(frozen=True)
class Fmt:
    """Unsigned fixed-point format with n bits in total, p of them before the binary point."""

    n: int
    p: int

    @property
    def f(self) -> int:
        return self.n - self.p

    @property
    def max_value(self) -> Fraction:
        return Fraction(2**self.n - 1, 2**self.f)


def ideal_add(x: Fmt, y: Fmt) -> Fmt:
    """Smallest format holding every exact sum: all fractional bits of both operands plus one carry bit."""
    p = max(x.p, y.p) + 1
    return Fmt(max(x.f, y.f) + p, p)


def ideal_mult(x: Fmt, y: Fmt) -> Fmt:
    return Fmt(x.n + y.n, x.p + y.p)


def truncation_bound(ideal: Fmt, out: Fmt) -> Fraction:
    """Worst loss from cutting an ideal result to out's fractional bits, assuming every residual is reachable."""
    if ideal.f > out.f:
        return Fraction(1, 2**out.f) - Fraction(1, 2**ideal.f)
    return Fraction(0)


def lattice_truncation_bound(x: Fmt, coef_num: int, coef: Fmt, out: Fmt) -> Fraction:
    """Worst loss for x times the constant coef_num / 2**coef.f.

    The exact product numerator is a * coef_num, so its dropped low bits are always a multiple of
    gcd(coef_num, 2**s). The largest reachable residual is therefore 2**s - gcd, not 2**s - 1.
    """
    f_ideal = x.f + coef.f
    s = f_ideal - out.f
    if s <= 0:
        return Fraction(0)
    return Fraction(2**s - gcd(coef_num, 2**s), 2**f_ideal)


def overflow_limit(ideal: Fmt, out: Fmt):
    """Operand bound that keeps every integer bit, or None when out has as many integer bits as the ideal."""
    return Fraction(2**out.p) if ideal.p > out.p else None


def _term(coefs: dict, constant) -> dict:
    return {"coefficients": {k: float(v) for k, v in coefs.items()}, "constant": float(constant)}


def input_contract(name: str, bound, err=0) -> PolyhedralIoContract:
    return PolyhedralIoContract.from_dict({
        "input_vars": [],
        "output_vars": [f"{name}_a", f"{name}_e"],
        "assumptions": [],
        "guarantees": [
            _term({f"{name}_a": 1}, bound),
            _term({f"{name}_a": -1}, 0),
            _term({f"{name}_e": 1}, err),
            _term({f"{name}_e": -1}, -Fraction(err)),
        ],
    })


def add_contract(x: str, xf: Fmt, y: str, yf: Fmt, z: str, zf: Fmt) -> PolyhedralIoContract:
    """Equation (6): z_e <= x_e + y_e + truncation, z_a <= x_a + y_a, z_a <= largest value of z."""
    ideal = ideal_add(xf, yf)
    limit = overflow_limit(ideal, zf)
    return PolyhedralIoContract.from_dict({
        "input_vars": [f"{x}_a", f"{x}_e", f"{y}_a", f"{y}_e"],
        "output_vars": [f"{z}_a", f"{z}_e"],
        "assumptions": [] if limit is None else [_term({f"{x}_a": 1, f"{y}_a": 1}, limit)],
        "guarantees": [
            _term({f"{z}_e": 1, f"{x}_e": -1, f"{y}_e": -1}, truncation_bound(ideal, zf)),
            _term({f"{z}_a": 1}, zf.max_value),
            _term({f"{z}_a": 1, f"{x}_a": -1, f"{y}_a": -1}, 0),
        ],
    })


def const_mult_contract(x: str, xf: Fmt, coef_q: Fraction, coef_err: Fraction, coef_fmt: Fmt,
                        z: str, zf: Fmt, trunc: Fraction) -> PolyhedralIoContract:
    """Multiplication by a stored constant coef_q whose ideal value is coef_q + coef_err.

    Propagated error from the paper's product formula with y = the constant:
    x_a * y_e + y_a * x_e - x_e * y_e, which is linear here because y_a and y_e are numbers.
    """
    ideal = ideal_mult(xf, coef_fmt)
    limit = overflow_limit(ideal, zf)
    return PolyhedralIoContract.from_dict({
        "input_vars": [f"{x}_a", f"{x}_e"],
        "output_vars": [f"{z}_a", f"{z}_e"],
        "assumptions": [] if limit is None else [_term({f"{x}_a": coef_q}, limit)],
        "guarantees": [
            _term({f"{z}_e": 1, f"{x}_e": -(coef_q - coef_err), f"{x}_a": -coef_err}, trunc),
            _term({f"{z}_a": 1}, zf.max_value),
            _term({f"{z}_a": 1, f"{x}_a": -coef_q}, 0),
        ],
    })


def single_var_bound(contract: PolyhedralIoContract, var: str):
    """Tightest constant c with var <= c among the guarantee terms that mention only var, or None."""
    best = None
    for term in contract.g.terms:
        names = {v.name: c for v, c in term.variables.items()}
        if set(names) == {var} and names[var] > 0:
            value = term.constant / names[var]
            best = value if best is None else min(best, value)
    return best


@dataclass(frozen=True)
class FilterConfig:
    """3-tap direct-form filter y = c1 x[n-2] + c2 x[n-1] + c3 x[n] with one format per signal class."""

    coefs: tuple
    x: Fmt
    c: Fmt
    prod: Fmt
    acc: Fmt

    def key(self) -> str:
        fm = lambda f: f"{f.n}.{f.p}"
        return f"c={'/'.join(self.coefs)}|x={fm(self.x)}|c={fm(self.c)}|prod={fm(self.prod)}|acc={fm(self.acc)}"


def quantize_coef(decimal: str, fmt: Fmt):
    """Truncate a decimal coefficient toward zero to fmt; returns (numerator, stored value, ideal minus stored)."""
    ideal = Fraction(decimal)
    num = (ideal.numerator * 2**fmt.f) // ideal.denominator
    if num > 2**fmt.n - 1:
        raise ValueError(f"coefficient {decimal} does not fit {fmt}")
    stored = Fraction(num, 2**fmt.f)
    return num, stored, ideal - stored


def mult_trunc_constants(cfg: FilterConfig, lattice: bool) -> list:
    out = []
    for dec in cfg.coefs:
        num, _, _ = quantize_coef(dec, cfg.c)
        if lattice:
            out.append(lattice_truncation_bound(cfg.x, num, cfg.c, cfg.prod))
        else:
            out.append(truncation_bound(ideal_mult(cfg.x, cfg.c), cfg.prod))
    return out


def compose_filter(cfg: FilterConfig, lattice: bool = False):
    """Compose inputs, multipliers and the two adders in the order of the released case study.

    Returns (error bound, value bound, composed contract); raises ValueError when Pacti cannot compose.
    """
    mults, inputs = [], []
    for i, (dec, trunc) in enumerate(zip(cfg.coefs, mult_trunc_constants(cfg, lattice)), start=1):
        _, stored, err = quantize_coef(dec, cfg.c)
        inputs.append(input_contract(f"in{i}", cfg.x.max_value, 0))
        mults.append(const_mult_contract(f"in{i}", cfg.x, stored, err, cfg.c, f"mult_out{i}", cfg.prod, trunc))
    add1 = add_contract("mult_out1", cfg.prod, "mult_out2", cfg.prod, "add_out1", cfg.acc)
    add2 = add_contract("add_out1", cfg.acc, "mult_out3", cfg.prod, "add_out2", cfg.acc)
    system = inputs[0].compose(mults[0])
    for nxt in (inputs[1], mults[1], inputs[2], mults[2], add1, add2):
        system = system.compose(nxt)
    return single_var_bound(system, "add_out2_e"), single_var_bound(system, "add_out2_a"), system


PAPER_FILTER = FilterConfig(coefs=("0.2", "0.6", "0.2"), x=Fmt(6, 0), c=Fmt(6, 0), prod=Fmt(6, 0), acc=Fmt(6, 0))

# Fig. 5a of the paper: x1 + x2 -> x3, x3 + x4 -> x5.
TWO_ADDER = {"x1": Fmt(5, 2), "x2": Fmt(5, 3), "x3": Fmt(5, 3), "x4": Fmt(7, 3), "x5": Fmt(6, 3)}


def two_adder_contracts(x3: Fmt = TWO_ADDER["x3"]):
    f = TWO_ADDER
    c1 = add_contract("p1", f["x1"], "p2", f["x2"], "p3", x3)
    c2 = add_contract("p3", x3, "p4", f["x4"], "p5", f["x5"])
    return c1, c2


def two_adder_system(bounds: dict):
    """Composition in the case study's order: (C1 || C2), then each input contract from the left."""
    c1, c2 = two_adder_contracts()
    system = c1.compose(c2)
    for name in ("p1", "p2", "p4"):
        system = input_contract(name, bounds[name], 0).compose(system)
    return system


def word_length_search(bounds: dict, error_spec: float = 0.1, widths=range(5, 10), int_bits: int = 3):
    """Quotient the top-level spec by the input contracts, then return the first x3 width whose adders refine it."""
    spec = PolyhedralIoContract.from_dict({
        "input_vars": [], "output_vars": ["p5_a", "p5_e"], "assumptions": [],
        "guarantees": [_term({"p5_e": 1}, error_spec)],
    })
    local = spec
    for name in ("p1", "p2", "p4"):
        local = local.quotient(input_contract(name, bounds[name], 0))
    tried = []
    for n in widths:
        c1, c2 = two_adder_contracts(Fmt(n, int_bits))
        try:
            ok = c1.compose(c2).refines(local)
        except ValueError:
            ok = False
        tried.append((n, bool(ok)))
        if ok:
            return n, tried, local
    return None, tried, local
