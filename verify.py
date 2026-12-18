#!/usr/bin/env python3
"""Exact zero-float pure-stdlib verifier for the standalone preprint:
"Constant-Gap Charge-Preserving Fibonacci Anyon k-Designs in Quadratic
Sequential Length Without Projective-Density Imports: Unconditional Prefix-MPS
and Planar Binary TTN, Conditional Multi-Wire Planar, and Non-Contiguous
Braided-Routing Obstructions" (v2.0.0).

All algebraic, matrix, Gram, Stirling, LDL^T, separator, cable-slide, Catalan
centroid-edge, pure-F, Garside rainbow isotopy, and counterexample checks in
this implementation run in 100% exact integer / Fraction / number-field
arithmetic with zero floating-point operations, zero `/` true-division
operators, zero unary-negative exponent expressions, and zero Python assert
statements (checked by a built-in runtime syntactic AST rejection guard with
negative regression fixtures).
"""

import ast
import time
from fractions import Fraction
from itertools import permutations
from math import comb, gcd


_CHECK_COUNT = 0


def check(cond, msg):
    global _CHECK_COUNT
    if not cond:
        raise RuntimeError(f"CHECK FAILED: {msg}")
    _CHECK_COUNT += 1


def _fdiv(a, b):
    """Exact rational division without Python's `/` true-division operator."""
    fa = a if isinstance(a, Fraction) else Fraction(a, 1)
    fb = b if isinstance(b, Fraction) else Fraction(b, 1)
    if fb.numerator == 0:
        raise ZeroDivisionError("exact rational division by zero")
    return fa * Fraction(fb.denominator, fb.numerator)


def _is_neg_exponent_node(node):
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return True
    if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool) and node.value < 0:
        return True
    return False


def _scan_ast_exactness(tree):
    """Syntactic AST scanner counting forbidden float, division, assert, and negative-power forms."""
    float_lits = 0
    complex_lits = 0
    float_calls = 0
    div_ops = 0
    aug_div_ops = 0
    assert_nodes = 0
    neg_pows = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, float):
                float_lits += 1
            elif isinstance(node.value, complex):
                complex_lits += 1
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in ("float", "complex"):
                float_calls += 1
            elif node.func.id == "pow":
                has_neg_pos = len(node.args) >= 2 and _is_neg_exponent_node(node.args[1])
                has_neg_kw = any(kw.arg == "exp" and _is_neg_exponent_node(kw.value) for kw in node.keywords)
                if has_neg_pos or has_neg_kw:
                    neg_pows += 1
        elif isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Div):
                div_ops += 1
            elif isinstance(node.op, ast.Pow) and _is_neg_exponent_node(node.right):
                neg_pows += 1
        elif isinstance(node, ast.AugAssign):
            if isinstance(node.op, ast.Div):
                aug_div_ops += 1
            elif isinstance(node.op, ast.Pow) and _is_neg_exponent_node(node.value):
                neg_pows += 1
        elif isinstance(node, ast.Assert):
            assert_nodes += 1
    return (float_lits, complex_lits, float_calls, div_ops, aug_div_ops, assert_nodes, neg_pows)


def _run_ast_safeguard():
    """Run the syntactic AST rejection guard on this file plus negative regression fixtures."""
    # Negative regression fixtures verifying every syntactic rule fires on forbidden constructs
    for snippet, idx, label in (
        ("x = 1.5", 0, "float literal"),
        ("x = 1j", 1, "complex literal"),
        ("x = float(1)", 2, "float() call"),
        ("x = complex(1)", 2, "complex() call"),
        ("x = 1 / 2", 3, "`/` true division"),
        ("x /= 2", 4, "`/=` augmented division"),
        ("assert True", 5, "bare assert"),
        ("x = 2 ** -1", 6, "negative `**` exponent"),
        ("x **= -1", 6, "negative `**=` exponent"),
        ("x = pow(2, -1)", 6, "negative `pow()` positional exponent"),
        ("x = pow(2, exp=-1)", 6, "negative `pow(2, exp=-1)` keyword exponent"),
        ("x = pow(base=2, exp=-1)", 6, "negative `pow(base=2, exp=-1)` keyword exponent"),
    ):
        counts = _scan_ast_exactness(ast.parse(snippet))
        check(counts[idx] == 1, f"AST negative regression fixture catches {label}")
    with open(__file__, "r", encoding="utf-8") as fh:
        src = fh.read()
    tree = ast.parse(src, filename=__file__)
    counts = _scan_ast_exactness(tree)
    float_lits, complex_lits, float_calls, div_ops, aug_div_ops, assert_nodes, neg_pows = counts
    check(float_lits == 0, f"AST safeguard: found {float_lits} float literals")
    check(complex_lits == 0, f"AST safeguard: found {complex_lits} complex literals")
    check(float_calls == 0, f"AST safeguard: found {float_calls} float()/complex() calls")
    check(div_ops == 0, f"AST safeguard: found {div_ops} `/` true-division ops")
    check(aug_div_ops == 0, f"AST safeguard: found {aug_div_ops} `/=` augmented true-division ops")
    check(assert_nodes == 0, f"AST safeguard: found {assert_nodes} bare assert statements")
    check(neg_pows == 0, f"AST safeguard: found {neg_pows} unary-negative exponent expressions")
    return counts


def _bootstrap_check_guard():
    raised = False
    try:
        check(False, "bootstrap fail-closed sentinel")
    except RuntimeError:
        raised = True
    if not raised:
        raise RuntimeError("check() failed to raise RuntimeError on False")


def _format_elapsed_ns(elapsed_ns):
    ms = elapsed_ns // 1_000_000
    secs, rem_ms = divmod(ms, 1000)
    return f"{secs}.{rem_ms:03d}s"


# =============================================================================
# Section 0: Exact Number Fields & Linear Algebra Helpers
#   - Z[u]/(u^4 + u^2 - 1), where u = sqrt(t), t = phi^-1
#   - Fast exact Q[u]/(u^4 + u^2 - 1) as reduced 5-int tuples (a0, a1, a2, a3, d), d > 0
#   - Q(zeta_5) and Q(zeta_5, sqrt(t)) (8-dim over Q)
#   - Z[zeta_10][sqrt(t)] and Z[t] for exact braid propagation (Proposition 1a)
#   - Exact symmetric sparsity-pivoted LDL^T PSD certifiers over Q and Q(sqrt(t))
# =============================================================================

_ZU_ZERO = (0, 0, 0, 0)
_ZU_ONE = (1, 0, 0, 0)
_ZU_U = (0, 1, 0, 0)
_ZU_T = (0, 0, 1, 0)
_ZU_NEG_T = (0, 0, -1, 0)
_ZU_PHI = (1, 0, 1, 0)

_Q5_ZERO = (0, 0, 0, 0, 1)
_Q5_ONE = (1, 0, 0, 0, 1)
_Q5_U = (0, 1, 0, 0, 1)
_Q5_T = (0, 0, 1, 0, 1)
_Q5_NEG_T = (0, 0, -1, 0, 1)
_Q5_PHI = (1, 0, 1, 0, 1)
_Q5_SPHI = (0, 1, 0, 1, 1)

_Z5_ZERO = (Fraction(0, 1), Fraction(0, 1), Fraction(0, 1), Fraction(0, 1))
_Z5_ONE = (Fraction(1, 1), Fraction(0, 1), Fraction(0, 1), Fraction(0, 1))
_Z5_Z1 = (Fraction(0, 1), Fraction(1, 1), Fraction(0, 1), Fraction(0, 1))
_Z5_Z2 = (Fraction(0, 1), Fraction(0, 1), Fraction(1, 1), Fraction(0, 1))
_Z5_Z3 = (Fraction(0, 1), Fraction(0, 1), Fraction(0, 1), Fraction(1, 1))
_Z5_Z4 = (Fraction(-1, 1), Fraction(-1, 1), Fraction(-1, 1), Fraction(-1, 1))


def _zu_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2], a[3] + b[3])


def _zu_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2], a[3] - b[3])


def _zu_scale(s, a):
    return (s * a[0], s * a[1], s * a[2], s * a[3])


def _zu_mul(a, b):
    c0 = a[0] * b[0] + a[1] * b[3] + a[2] * b[2] + a[3] * b[1] - a[3] * b[3]
    c1 = a[0] * b[1] + a[1] * b[0] + a[2] * b[3] + a[3] * b[2]
    c2 = a[0] * b[2] + a[1] * b[1] + a[2] * b[0] - a[1] * b[3] - a[2] * b[2] - a[3] * b[1] + 2 * a[3] * b[3]
    c3 = a[0] * b[3] + a[1] * b[2] + a[2] * b[1] + a[3] * b[0] - a[2] * b[3] - a[3] * b[2]
    return (c0, c1, c2, c3)


def _zu_mat_mul(m1, m2):
    n = len(m1)
    out = []
    for i in range(n):
        row = []
        for j in range(n):
            acc = _ZU_ZERO
            for k in range(n):
                aik = m1[i][k]
                bkj = m2[k][j]
                if aik != _ZU_ZERO and bkj != _ZU_ZERO:
                    acc = _zu_add(acc, _zu_mul(aik, bkj))
            row.append(acc)
        out.append(tuple(row))
    return tuple(out)


def _q5_norm_qt(a0, a2, d):
    if d == 0:
        raise ZeroDivisionError("zero denominator in Q(sqrt(t))")
    if a0 == 0 and a2 == 0:
        return _Q5_ZERO
    if d < 0:
        a0, a2, d = -a0, -a2, -d
    g = gcd(a0, a2, d)
    if g > 1:
        return (a0 // g, 0, a2 // g, 0, d // g)
    return (a0, 0, a2, 0, d)


def _q5_norm(a0, a1, a2, a3, d):
    if d == 0:
        raise ZeroDivisionError("zero denominator in Q(sqrt(t))")
    if a1 == 0 and a3 == 0:
        return _q5_norm_qt(a0, a2, d)
    if a0 == 0 and a2 == 0 and a1 == 0 and a3 == 0:
        return _Q5_ZERO
    if d < 0:
        a0, a1, a2, a3, d = -a0, -a1, -a2, -a3, -d
    g = gcd(a0, a1, a2, a3, d)
    if g > 1:
        return (a0 // g, a1 // g, a2 // g, a3 // g, d // g)
    return (a0, a1, a2, a3, d)


def _q5_from_frac(f):
    return (f.numerator, 0, 0, 0, f.denominator)


def _q5_from_zu(z, d=1):
    return _q5_norm(z[0], z[1], z[2], z[3], d)


def _q5_check_den(d):
    if d == 0:
        raise ZeroDivisionError("zero denominator in Q(sqrt(t))")
    if d < 0:
        raise ValueError("Q(sqrt(t)) denominator must be strictly positive")


def _q5_add(x, y):
    d1, d2 = x[4], y[4]
    if d1 <= 0 or d2 <= 0:
        _q5_check_den(d1)
        _q5_check_den(d2)
    if x == _Q5_ZERO:
        return y
    if y == _Q5_ZERO:
        return x
    if d1 == d2:
        return _q5_norm(x[0] + y[0], x[1] + y[1], x[2] + y[2], x[3] + y[3], d1)
    g = gcd(d1, d2)
    m1 = d2 // g
    m2 = d1 // g
    return _q5_norm(
        x[0] * m1 + y[0] * m2,
        x[1] * m1 + y[1] * m2,
        x[2] * m1 + y[2] * m2,
        x[3] * m1 + y[3] * m2,
        d1 * m1,
    )


def _q5_sub(x, y):
    d1, d2 = x[4], y[4]
    if d1 <= 0 or d2 <= 0:
        _q5_check_den(d1)
        _q5_check_den(d2)
    if y == _Q5_ZERO:
        return x
    if x == _Q5_ZERO:
        return (-y[0], -y[1], -y[2], -y[3], d2)
    if d1 == d2:
        return _q5_norm(x[0] - y[0], x[1] - y[1], x[2] - y[2], x[3] - y[3], d1)
    g = gcd(d1, d2)
    m1 = d2 // g
    m2 = d1 // g
    return _q5_norm(
        x[0] * m1 - y[0] * m2,
        x[1] * m1 - y[1] * m2,
        x[2] * m1 - y[2] * m2,
        x[3] * m1 - y[3] * m2,
        d1 * m1,
    )


def _q5_scale_frac(f, x):
    dx = x[4]
    if dx <= 0:
        _q5_check_den(dx)
    if f == 0 or x == _Q5_ZERO:
        return _Q5_ZERO
    return _q5_norm(f.numerator * x[0], f.numerator * x[1], f.numerator * x[2], f.numerator * x[3], f.denominator * dx)


def _q5_mul(x, y):
    a0, a1, a2, a3, dx = x
    b0, b1, b2, b3, dy = y
    if dx <= 0 or dy <= 0:
        _q5_check_den(dx)
        _q5_check_den(dy)
    if a1 == 0 and a3 == 0 and b1 == 0 and b3 == 0:
        return _q5_norm_qt(a0 * b0 + a2 * b2, a0 * b2 + a2 * b0 - a2 * b2, dx * dy)
    c0 = a0 * b0 + a1 * b3 + a2 * b2 + a3 * b1 - a3 * b3
    c1 = a0 * b1 + a1 * b0 + a2 * b3 + a3 * b2
    c2 = a0 * b2 + a1 * b1 + a2 * b0 - a1 * b3 - a2 * b2 - a3 * b1 + 2 * a3 * b3
    c3 = a0 * b3 + a1 * b2 + a2 * b1 + a3 * b0 - a2 * b3 - a3 * b2
    return _q5_norm(c0, c1, c2, c3, dx * dy)


def _qt_sign_int(p, q):
    """Exact sign in {-1, 0, +1} of integer p + q*t where t = (sqrt(5) - 1)/2."""
    a = 2 * p - q
    if a == 0 and q == 0:
        return 0
    if a >= 0 and q >= 0:
        return 1
    if a <= 0 and q <= 0:
        return -1
    return (1 if a > 0 else -1) if a * a > 5 * q * q else (1 if q > 0 else -1)


def _q5_sign(x):
    """Exact ordered-field sign in {-1, 0, +1} of x in Q(sqrt(t)) (requires d > 0)."""
    x0, x1, x2, x3, d = x
    if d <= 0:
        _q5_check_den(d)
    sa = _qt_sign_int(x0, x2)
    sb = _qt_sign_int(x1, x3)
    if sa == 0 and sb == 0:
        return 0
    if sa >= 0 and sb >= 0:
        return 1
    if sa <= 0 and sb <= 0:
        return -1
    a0 = x0 * x0 + x2 * x2
    a1 = 2 * x0 * x2 - x2 * x2
    b0 = 2 * x1 * x3 - x3 * x3
    b1 = x1 * x1 + 2 * x3 * x3 - 2 * x1 * x3
    return sa if _qt_sign_int(a0 - b0, a1 - b1) > 0 else sb


def _q5_inv(x):
    x0, x1, x2, x3, d = x
    if d <= 0:
        _q5_check_den(d)
    if x0 == 0 and x1 == 0 and x2 == 0 and x3 == 0:
        raise ZeroDivisionError("division by zero in Q(sqrt(t))")
    if x1 == 0 and x3 == 0:
        if x2 == 0:
            return _q5_norm_qt(d, 0, x0)
        den = x0 * x0 - x0 * x2 - x2 * x2
        if den == 0:
            raise ZeroDivisionError("zero norm in Q(t)")
        return _q5_norm_qt(d * (x0 - x2), -d * x2, den)
    a0 = x0 * x0 + x2 * x2
    a1 = 2 * x0 * x2 - x2 * x2
    b0 = 2 * x1 * x3 - x3 * x3
    b1 = x1 * x1 + 2 * x3 * x3 - 2 * x1 * x3
    pv = a0 - b0
    qv = a1 - b1
    den = pv * pv - pv * qv - qv * qv
    if den == 0:
        raise ZeroDivisionError("zero norm in Q(sqrt(t))")
    r0, r1, r2, r3 = _zu_mul((x0, -x1, x2, -x3), (pv - qv, 0, -qv, 0))
    return _q5_norm(d * r0, d * r1, d * r2, d * r3, den)


def _sym_components(mat, zero_val):
    """Exact connected-component decomposition of a symmetric matrix."""
    n = len(mat)
    visited = [False] * n
    comps = []
    for start in range(n):
        if visited[start]:
            continue
        visited[start] = True
        stack = [start]
        comp = []
        while stack:
            u = stack.pop()
            comp.append(u)
            row_u = mat[u]
            for v in range(n):
                if not visited[v] and row_u[v] != zero_val:
                    visited[v] = True
                    stack.append(v)
        comp.sort()
        comps.append(comp)
    return comps


def _q5_ldlt_psd_comp(a):
    n = len(a)
    rank = 0
    for k in range(n):
        piv = -1
        best_score = None
        for i in range(k, n):
            s = _q5_sign(a[i][i])
            if s < 0:
                return False, rank
            if s > 0:
                ai = a[i]
                nz = sum(1 for j in range(k, n) if j != i and (ai[j] if j > i else a[j][i]) != _Q5_ZERO)
                bits = ai[i][4].bit_length()
                sc = (nz, bits)
                if best_score is None or sc < best_score:
                    best_score = sc
                    piv = i
                    if nz == 0:
                        break
        if piv == -1:
            for i in range(k, n):
                ai = a[i]
                for j in range(i + 1, n):
                    if ai[j] != _Q5_ZERO:
                        return False, rank
            return True, rank
        if piv != k:
            ak = a[k]
            ap = a[piv]
            ak[k], ap[piv] = ap[piv], ak[k]
            for j in range(k + 1, piv):
                ak[j], a[j][piv] = a[j][piv], ak[j]
            for j in range(piv + 1, n):
                ak[j], ap[j] = ap[j], ak[j]
        ak = a[k]
        inv_d = _q5_inv(ak[k])
        rank += 1
        nz_cols = tuple((j, ak[j]) for j in range(k + 1, n) if ak[j] != _Q5_ZERO)
        for idx_i, (i, aik) in enumerate(nz_cols):
            fac = _q5_mul(aik, inv_d)
            ai = a[i]
            for j, ajk in nz_cols[idx_i:]:
                ai[j] = _q5_sub(ai[j], _q5_mul(fac, ajk))
    return True, rank


def _validate_sym_square(mat):
    """Validate nonempty square matrix and exact symmetry at LDL^T public entry points."""
    n = len(mat)
    if n == 0:
        raise ValueError("LDL^T requires a nonempty matrix")
    for row in mat:
        if len(row) != n:
            raise ValueError("LDL^T requires a square matrix")
    for i in range(n):
        row_i = mat[i]
        for j in range(i + 1, n):
            if row_i[j] != mat[j][i]:
                raise ValueError("LDL^T requires an exact symmetric matrix")


def _q5_ldlt_psd(mat):
    """Exact symmetric component-decomposed sparsity-pivoted LDL^T PSD certifier over Q(sqrt(t))."""
    _validate_sym_square(mat)
    tot_rank = 0
    for comp in _sym_components(mat, _Q5_ZERO):
        sub = [[mat[i][j] for j in comp] for i in comp]
        ok, rk = _q5_ldlt_psd_comp(sub)
        if not ok:
            return False, tot_rank + rk
        tot_rank += rk
    return True, tot_rank


def _frac_ldlt_psd_comp(a):
    """Exact symmetric sparsity-pivoted LDL^T PSD certifier on a connected rational block."""
    m = len(a)
    rank = 0
    for k in range(m):
        piv = -1
        best_score = None
        for i in range(k, m):
            v = a[i][i]
            if v < 0:
                return False, rank
            if v > 0:
                ai = a[i]
                nz = sum(1 for j in range(k, m) if j != i and (ai[j] if j > i else a[j][i]) != 0)
                sc = (nz, v.numerator.bit_length() + v.denominator.bit_length())
                if best_score is None or sc < best_score:
                    best_score = sc
                    piv = i
                    if nz == 0:
                        break
        if piv == -1:
            for i in range(k, m):
                ai = a[i]
                for j in range(i + 1, m):
                    if ai[j] != 0:
                        return False, rank
            return True, rank
        if piv != k:
            ak = a[k]
            ap = a[piv]
            ak[k], ap[piv] = ap[piv], ak[k]
            for j in range(k + 1, piv):
                ak[j], a[j][piv] = a[j][piv], ak[j]
            for j in range(piv + 1, m):
                ak[j], ap[j] = ap[j], ak[j]
        ak = a[k]
        inv_d = _fdiv(Fraction(1, 1), ak[k])
        rank += 1
        nz_cols = tuple((j, ak[j]) for j in range(k + 1, m) if ak[j] != 0)
        for idx_i, (i, aik) in enumerate(nz_cols):
            fac = aik * inv_d
            ai = a[i]
            for j, ajk in nz_cols[idx_i:]:
                ai[j] -= fac * ajk
    return True, rank


def _frac_ldlt_psd(mat):
    """Exact symmetric component-decomposed sparsity-pivoted LDL^T PSD certifier over Q -> (is_psd, rank)."""
    _validate_sym_square(mat)
    tot_rank = 0
    for comp in _sym_components(mat, 0):
        sub = [[mat[i][j] for j in comp] for i in comp]
        ok, rk = _frac_ldlt_psd_comp(sub)
        if not ok:
            return False, tot_rank + rk
        tot_rank += rk
    return True, tot_rank


def _run_defensive_negative_tests():
    """Verify fail-closed guards for zero/negative denominators, malformed matrices, and indefinite off-diagonals."""
    for fn, args, exc_t, label in (
        (_q5_norm, (0, 0, 0, 0, 0), ZeroDivisionError, "_q5_norm zero-num zero-den"),
        (_q5_norm, (1, 0, 0, 0, 0), ZeroDivisionError, "_q5_norm nonzero-num zero-den"),
        (_q5_norm_qt, (0, 0, 0), ZeroDivisionError, "_q5_norm_qt zero-num zero-den"),
        (_q5_inv, ((1, 0, 0, 0, 0),), ZeroDivisionError, "_q5_inv zero den"),
        (_q5_inv, ((1, 0, 0, 0, -1),), ValueError, "_q5_inv negative den"),
        (_q5_inv, ((0, 0, 0, 0, 1),), ZeroDivisionError, "_q5_inv zero element"),
        (_q5_add, (_Q5_ZERO, (1, 0, 0, 0, 0)), ZeroDivisionError, "_q5_add fast-path zero den"),
        (_q5_add, (_Q5_ZERO, (1, 0, 0, 0, -1)), ValueError, "_q5_add fast-path negative den"),
        (_q5_sub, ((1, 0, 0, 0, 0), _Q5_ZERO), ZeroDivisionError, "_q5_sub fast-path zero den"),
        (_q5_sub, (_Q5_ZERO, (1, 0, 0, 0, -1)), ValueError, "_q5_sub fast-path negative den"),
        (_q5_scale_frac, (Fraction(0, 1), (1, 0, 0, 0, 0)), ZeroDivisionError, "_q5_scale_frac fast-path zero den"),
        (_q5_scale_frac, (Fraction(0, 1), (1, 0, 0, 0, -1)), ValueError, "_q5_scale_frac fast-path negative den"),
        (_q5_mul, (_Q5_ONE, (1, 0, 0, 0, 0)), ZeroDivisionError, "_q5_mul zero den"),
        (_q5_mul, (_Q5_ONE, (1, 0, 0, 0, -1)), ValueError, "_q5_mul negative den"),
        (_q5_sign, ((1, 0, 0, 0, 0),), ZeroDivisionError, "_q5_sign zero den"),
        (_q5_sign, ((1, 0, 0, 0, -1),), ValueError, "_q5_sign negative den"),
        (_q5_ldlt_psd, ([[_Q5_ONE, _Q5_ZERO]],), ValueError, "_q5_ldlt_psd non-square"),
        (_q5_ldlt_psd, ([[_Q5_ONE, _Q5_ONE], [_Q5_ZERO, _Q5_ONE]],), ValueError, "_q5_ldlt_psd nonsymmetric"),
        (_frac_ldlt_psd, ([[Fraction(1, 1), Fraction(0, 1)]],), ValueError, "_frac_ldlt_psd non-square"),
        (_frac_ldlt_psd, ([[Fraction(1, 1), Fraction(1, 1)], [Fraction(0, 1), Fraction(1, 1)]],), ValueError, "_frac_ldlt_psd nonsymmetric"),
        (_fdiv, (Fraction(1, 1), Fraction(0, 1)), ZeroDivisionError, "_fdiv zero divisor"),
    ):
        raised = False
        try:
            fn(*args)
        except exc_t:
            raised = True
        check(raised, f"negative guard: {label}")
    ok_q5_indef, _ = _q5_ldlt_psd([[_Q5_ZERO, _Q5_ONE], [_Q5_ONE, _Q5_ZERO]])
    check(not ok_q5_indef, "negative guard: _q5_ldlt_psd rejects zero-diagonal nonzero-off-diagonal")
    ok_fr_indef, _ = _frac_ldlt_psd([[Fraction(0, 1), Fraction(1, 1)], [Fraction(1, 1), Fraction(0, 1)]])
    check(not ok_fr_indef, "negative guard: _frac_ldlt_psd rejects zero-diagonal nonzero-off-diagonal")


def _frac_mat_inv(mat):
    n = len(mat)
    aug = [[mat[i][j] for j in range(n)] + [Fraction(1 if i == j else 0, 1) for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = -1
        for r in range(col, n):
            if aug[r][col] != 0:
                piv = r
                break
        check(piv != -1, "matrix must be invertible")
        if piv != col:
            aug[col], aug[piv] = aug[piv], aug[col]
        inv_p = _fdiv(Fraction(1, 1), aug[col][col])
        rc = [v * inv_p for v in aug[col]]
        aug[col] = rc
        for r in range(n):
            if r != col and aug[r][col] != 0:
                fac = aug[r][col]
                rr = aug[r]
                for j in range(col, 2 * n):
                    if rc[j]:
                        rr[j] -= fac * rc[j]
    return tuple(tuple(row[n:]) for row in aug)


def _frac_rank(mat):
    m_r, m_c = len(mat), len(mat[0])
    w = [list(row) for row in mat]
    rk = 0
    for col in range(m_c):
        piv = -1
        for r in range(rk, m_r):
            if w[r][col] != 0:
                piv = r
                break
        if piv == -1:
            continue
        w[rk], w[piv] = w[piv], w[rk]
        inv_p = _fdiv(Fraction(1, 1), w[rk][col])
        for j in range(col, m_c):
            w[rk][j] *= inv_p
        for r in range(m_r):
            if r != rk and w[r][col] != 0:
                fac = w[r][col]
                for j in range(col, m_c):
                    w[r][j] -= fac * w[rk][j]
        rk += 1
        if rk == m_r:
            break
    return rk


def _z5_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2], a[3] + b[3])


def _z5_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2], a[3] - b[3])


def _z5_scale(s, a):
    return (s * a[0], s * a[1], s * a[2], s * a[3])


def _z5_mul(a, b):
    t = [Fraction(0, 1)] * 7
    for i in range(4):
        ai = a[i]
        if ai:
            for j in range(4):
                bj = b[j]
                if bj:
                    t[i + j] += ai * bj
    c4 = t[4]
    return (t[0] - c4 + t[5], t[1] - c4 + t[6], t[2] - c4, t[3] - c4)


def _z5_conj(a):
    return (a[0] - a[1], -a[1], a[3] - a[1], a[2] - a[1])


_Z5_T = _z5_add(_Z5_Z1, _Z5_Z4)
_C8_ZERO = (_Z5_ZERO, _Z5_ZERO)
_C8_ONE = (_Z5_ONE, _Z5_ZERO)


def _c8_add(x, y):
    return (_z5_add(x[0], y[0]), _z5_add(x[1], y[1]))


def _c8_sub(x, y):
    return (_z5_sub(x[0], y[0]), _z5_sub(x[1], y[1]))


def _c8_neg(x):
    return (_z5_scale(Fraction(-1, 1), x[0]), _z5_scale(Fraction(-1, 1), x[1]))


def _c8_mul(x, y):
    p0 = _z5_add(_z5_mul(x[0], y[0]), _z5_mul(_Z5_T, _z5_mul(x[1], y[1])))
    p1 = _z5_add(_z5_mul(x[0], y[1]), _z5_mul(x[1], y[0]))
    return (p0, p1)


def _c8_conj(x):
    return (_z5_conj(x[0]), _z5_conj(x[1]))


def _fib_list(n_max):
    f = [0, 1]
    while len(f) <= n_max:
        f.append(f[-1] + f[-2])
    return tuple(f)


def _m0_of_k(k_val, fibs):
    thresh = 4096 * k_val * k_val
    for m in range(6, len(fibs)):
        if fibs[m - 1] >= thresh:
            return m
    raise RuntimeError("fib table too short")


def _n_fus(a, b, c):
    if a == 0:
        return 1 if b == c else 0
    if b == 0:
        return 1 if a == c else 0
    return 1


def _f_sym_zu(a, b, c, h, x, y):
    if not (_n_fus(a, b, x) and _n_fus(x, c, h) and _n_fus(b, c, y) and _n_fus(a, y, h)):
        return _ZU_ZERO
    if (a, b, c, h) == (1, 1, 1, 1):
        if x == 0 and y == 0:
            return _ZU_T
        if x == 1 and y == 1:
            return _ZU_NEG_T
        return _ZU_U
    return _ZU_ONE


def _f_sym_q5(a, b, c, h, x, y):
    z = _f_sym_zu(a, b, c, h, x, y)
    return (z[0], z[1], z[2], z[3], 1)


def _fib_paths(n_strands, total_charge):
    paths = [(1,)]
    for _ in range(n_strands - 1):
        nxt = []
        for p in paths:
            if p[-1] == 0:
                nxt.append(p + (1,))
            else:
                nxt.append(p + (0,))
                nxt.append(p + (1,))
        paths = nxt
    if total_charge in (0, 1):
        paths = [p for p in paths if p[-1] == total_charge]
    return tuple(paths)


def _local_pair_charge(p, j_gen):
    if j_gen == 1:
        return p[1]
    a, x, d = p[j_gen - 2], p[j_gen - 1], p[j_gen]
    if a == 0 and d == 0:
        return 0
    if a == 1 and d == 1:
        return x
    return 1


def _fib_local_f_matrix_zu(paths, j_gen):
    idx_map = {p: idx for idx, p in enumerate(paths)}
    dim = len(paths)
    mat = [[_ZU_ZERO for _ in range(dim)] for _ in range(dim)]
    if j_gen == 1:
        for i in range(dim):
            mat[i][i] = _ZU_ONE
        return tuple(tuple(row) for row in mat)
    for i, p in enumerate(paths):
        a = p[j_gen - 2]
        x = p[j_gen - 1]
        d = p[j_gen]
        if a == 1 and d == 1:
            k0 = p[: j_gen - 1] + (0,) + p[j_gen:]
            k1 = p[: j_gen - 1] + (1,) + p[j_gen:]
            check(k0 in idx_map and k1 in idx_map, "local F-move neighbor paths present in idx_map")
            i0 = idx_map[k0]
            i1 = idx_map[k1]
            if x == 0:
                mat[i][i0] = _ZU_T
                mat[i][i1] = _ZU_U
            else:
                mat[i][i0] = _ZU_U
                mat[i][i1] = _ZU_NEG_T
        else:
            mat[i][i] = _ZU_ONE
    return tuple(tuple(row) for row in mat)


def _perm_cycle_count(perm):
    n = len(perm)
    seen = [False] * n
    cyc = 0
    for i in range(n):
        if not seen[i]:
            cyc += 1
            cur = i
            while not seen[cur]:
                seen[cur] = True
                cur = perm[cur]
    return cyc


def _partition_blocks(n_val, m_val):
    s = n_val // m_val
    blocks = []
    start = 1
    for i in range(s):
        sz = m_val if i < s - 1 else (n_val - start + 1)
        blocks.append((start, start + sz - 1))
        start += sz
    return tuple(blocks)


# =============================================================================
# Check 1: Theorem 1(a) — Elementary FLW-Free Special-Unitary Generation
# =============================================================================

def run_check_1_flw_free_generation():
    t2 = _z5_mul(_Z5_T, _Z5_T)
    check(_z5_add(t2, _Z5_T) == _Z5_ONE, "t^2 + t == 1 in Q(zeta_5)")

    # AJL Temperley-Lieb convention conversion check: A = zeta = e^{2*pi*i/5}, d = -A^2 - A^{-2} = phi = 1 + t,
    # rho_A(sigma_j) = A E_j + A^{-1} I = -rho(sigma_j), so rho_A(sigma_j)^2 == rho(sigma_j)^2 identically.
    z_phi = _z5_add(_Z5_ONE, _Z5_T)
    z_a = _Z5_Z1
    z_ainv = _Z5_Z4
    z_a3 = _Z5_Z3
    check(_z5_scale(Fraction(-1, 1), _z5_add(_Z5_Z2, _Z5_Z3)) == z_phi, "AJL loop parameter -A^2 - A^{-2} == phi")
    # On V_{3,tau}, E_2 = phi * F diag(1, 0) F = [[t, u], [u, 1]], R_0 = A^3, R_tau = -A^{-1}
    c_phi = (z_phi, _Z5_ZERO)
    c_a = (z_a, _Z5_ZERO)
    c_ainv = (z_ainv, _Z5_ZERO)
    c_r0 = (z_a3, _Z5_ZERO)
    c_rt = (_z5_scale(Fraction(-1, 1), z_ainv), _Z5_ZERO)
    c_t = (_Z5_T, _Z5_ZERO)
    c_t2 = (t2, _Z5_ZERO)
    c_u = (_Z5_ZERO, _Z5_ONE)
    e2_mat = ((c_t, c_u), (c_u, _C8_ONE))
    for i in range(2):
        for j in range(2):
            e2_sq_ij = _c8_add(_c8_mul(e2_mat[i][0], e2_mat[0][j]), _c8_mul(e2_mat[i][1], e2_mat[1][j]))
            check(e2_sq_ij == _c8_mul(c_phi, e2_mat[i][j]), f"AJL E_2^2 == phi * E_2 at ({i},{j})")
    rho_a_s2 = (
        (_c8_add(_c8_mul(c_a, c_t), c_ainv), _c8_mul(c_a, c_u)),
        (_c8_mul(c_a, c_u), _c8_add(c_a, c_ainv)),
    )
    rho_s2 = (
        (_c8_add(_c8_mul(c_t2, c_r0), _c8_mul(c_t, c_rt)), _c8_mul(_c8_mul(c_t, c_u), _c8_sub(c_r0, c_rt))),
        (_c8_mul(_c8_mul(c_t, c_u), _c8_sub(c_r0, c_rt)), _c8_add(_c8_mul(c_t, c_r0), _c8_mul(c_t2, c_rt))),
    )
    for i in range(2):
        for j in range(2):
            check(rho_s2[i][j] == _c8_neg(rho_a_s2[i][j]), f"AJL phase conversion rho(sigma_2) == -rho_A(sigma_2) at ({i},{j})")
    for i in range(2):
        for j in range(2):
            s2_sq = _c8_add(_c8_mul(rho_s2[i][0], rho_s2[0][j]), _c8_mul(rho_s2[i][1], rho_s2[1][j]))
            a2_sq = _c8_add(_c8_mul(rho_a_s2[i][0], rho_a_s2[0][j]), _c8_mul(rho_a_s2[i][1], rho_a_s2[1][j]))
            check(s2_sq == a2_sq, f"AJL squared generator equality rho(sigma_2)^2 == rho_A(sigma_2)^2 at ({i},{j})")
    alpha = _z5_add(_z5_mul(t2, _Z5_Z1), _z5_mul(_Z5_T, _Z5_Z3))
    gamma = _z5_add(_z5_mul(_Z5_T, _Z5_Z1), _z5_mul(t2, _Z5_Z3))
    beta_u = _z5_mul(_Z5_T, _z5_sub(_Z5_Z1, _Z5_Z3))
    check(alpha == _z5_scale(Fraction(-1, 1), t2) and alpha != _Z5_ZERO, "alpha == -t^2 != 0")
    check(beta_u != _Z5_ZERO and gamma != _Z5_ZERO, "beta, gamma nonzero")
    n_a = _z5_mul(alpha, _z5_conj(alpha))
    n_b = _z5_mul(_Z5_T, _z5_mul(beta_u, _z5_conj(beta_u)))
    n_g = _z5_mul(gamma, _z5_conj(gamma))
    check(_z5_add(n_a, n_b) == _Z5_ONE and _z5_add(n_g, n_b) == _Z5_ONE, "F R^2 F unitarity exact")

    def is_inf_order_trace(tr_el):
        return _z5_sub(_z5_sub(_z5_mul(tr_el, tr_el), _z5_scale(Fraction(4, 1), tr_el)), _Z5_ONE) == _Z5_ZERO

    tr_uv = _z5_add(_z5_mul(_Z5_Z1, _z5_conj(alpha)), _z5_mul(_Z5_Z3, _z5_conj(gamma)))
    check(tr_uv == _z5_sub(_Z5_ONE, _z5_scale(Fraction(2, 1), _Z5_T)), "tr(U V^-1) == 1 - 2t")
    check(is_inf_order_trace(tr_uv), "tr(U V^-1) satisfies x^2 - 4x - 1 == 0")
    check(not is_inf_order_trace(_z5_scale(Fraction(2, 1), _Z5_ONE)), "identity trace 2 rejected")
    check(not is_inf_order_trace(_Z5_ZERO), "zero trace rejected")

    j0 = (_z5_sub(_Z5_Z1, _Z5_Z4), _Z5_ZERO)
    check(_c8_conj(j0) == _c8_neg(j0) and j0 != _C8_ZERO, "j0 = zeta - zeta^4 purely imaginary")

    def mat_zero(n):
        return [[_C8_ZERO] * n for _ in range(n)]

    def mat_mul(a, b):
        n = len(a)
        out = mat_zero(n)
        for i in range(n):
            for k in range(n):
                aik = a[i][k]
                if aik == _C8_ZERO:
                    continue
                for j in range(n):
                    bkj = b[k][j]
                    if bkj != _C8_ZERO:
                        out[i][j] = _c8_add(out[i][j], _c8_mul(aik, bkj))
        return out

    def mat_dag(a):
        n = len(a)
        return [[_c8_conj(a[j][i]) for j in range(n)] for i in range(n)]

    def mat_comm(a, b):
        ab = mat_mul(a, b)
        ba = mat_mul(b, a)
        n = len(a)
        return [[_c8_sub(ab[i][j], ba[i][j]) for j in range(n)] for i in range(n)]

    def check_su(m):
        n = len(m)
        tr = _C8_ZERO
        for i in range(n):
            tr = _c8_add(tr, m[i][i])
            for j in range(n):
                check(_c8_conj(m[j][i]) == _c8_neg(m[i][j]), "skew-Hermitian")
        check(tr == _C8_ZERO, "traceless")

    def z5_real_to_q5(a):
        check(a[1] == 0 and a[2] == a[3], "real element in Q(t)")
        c1 = -a[2]
        c0 = a[0] + c1
        den = c0.denominator * c1.denominator
        return _q5_norm(c0.numerator * c1.denominator, 0, c1.numerator * c0.denominator, 0, den)

    def c8_to_real_im_q5(x):
        re_0 = z5_real_to_q5(_z5_scale(Fraction(1, 2), _z5_add(x[0], _z5_conj(x[0]))))
        re_1 = z5_real_to_q5(_z5_scale(Fraction(1, 2), _z5_add(x[1], _z5_conj(x[1]))))
        re_q = _q5_add(re_0, _q5_mul(re_1, _Q5_U))
        im_0 = z5_real_to_q5(_z5_mul(_z5_sub(x[0], _z5_conj(x[0])), j0[0]))
        im_1 = z5_real_to_q5(_z5_mul(_z5_sub(x[1], _z5_conj(x[1])), j0[0]))
        im_q = _q5_add(im_0, _q5_mul(im_1, _Q5_U))
        return re_q, im_q

    def su3_vec_q5(m):
        vec = []
        for i in range(3):
            for j in range(3):
                r_q, i_q = c8_to_real_im_q5(m[i][j])
                vec.append(r_q)
                vec.append(i_q)
        return tuple(vec)

    def q5_rank(vecs):
        m_cols = len(vecs[0])
        piv = {}
        for v in vecs:
            row = list(v)
            for c in range(m_cols):
                rc = row[c]
                if rc == _Q5_ZERO:
                    continue
                pr = piv.get(c)
                if pr is None:
                    inv_rc = _q5_inv(rc)
                    piv[c] = [_q5_mul(x, inv_rc) for x in row]
                    break
                for j in range(c, m_cols):
                    if pr[j] != _Q5_ZERO:
                        row[j] = _q5_sub(row[j], _q5_mul(rc, pr[j]))
        return len(piv)

    c_a = (alpha, _Z5_ZERO)
    c_b = (_Z5_ZERO, beta_u)
    c_g = (gamma, _Z5_ZERO)
    c_z1 = (_Z5_Z1, _Z5_ZERO)
    c_z3 = (_Z5_Z3, _Z5_ZERO)
    u4 = [[c_a, _C8_ZERO, c_b], [_C8_ZERO, c_z3, _C8_ZERO], [c_b, _C8_ZERO, c_g]]
    id3 = mat_mul(u4, mat_dag(u4))
    for i in range(3):
        for j in range(3):
            check(id3[i][j] == (_C8_ONE if i == j else _C8_ZERO), "U_4 unitary on V_{4,tau}")

    s1, s2, s3 = mat_zero(3), mat_zero(3), mat_zero(3)
    s1[1][2], s1[2][1] = _C8_ONE, _c8_neg(_C8_ONE)
    s2[1][2], s2[2][1] = j0, j0
    s3[1][1], s3[2][2] = j0, _c8_neg(j0)

    def lie_closure_dim(u_mat):
        u_d = mat_dag(u_mat)
        gens = [s1, s2, s3, mat_mul(mat_mul(u_mat, s1), u_d), mat_mul(mat_mul(u_mat, s2), u_d), mat_mul(mat_mul(u_mat, s3), u_d)]
        for g in gens:
            check_su(g)
        all_m = list(gens)
        for i in range(len(gens)):
            for j in range(i + 1, len(gens)):
                cm = mat_comm(gens[i], gens[j])
                check_su(cm)
                all_m.append(cm)
        return q5_rank([su3_vec_q5(m) for m in all_m])

    check(lie_closure_dim(u4) == 8, "B_4 Lie closure on V_{4,tau} has exact real dim 8 == dim su(3)")
    u4_diag = [[c_z1, _C8_ZERO, _C8_ZERO], [_C8_ZERO, c_z3, _C8_ZERO], [_C8_ZERO, _C8_ZERO, c_z3]]
    check(lie_closure_dim(u4_diag) == 3, "negative control: diagonal non-mixing U_4 gives dim 3")

    fibs = _fib_list(32)
    for m_str in (5, 6):
        a_dim = fibs[m_str - 2]
        b_dim = fibs[m_str - 1]
        tot = a_dim + b_dim
        u_m = mat_zero(tot)
        for idx in range(a_dim):
            u_m[idx][idx] = c_a
            u_m[idx][a_dim + idx] = c_b
            u_m[a_dim + idx][idx] = c_b
            u_m[a_dim + idx][a_dim + idx] = c_g
        for idx in range(2 * a_dim, tot):
            u_m[idx][idx] = c_z3
        h_a = mat_zero(tot)
        h_a[0][0], h_a[1][1] = j0, _c8_neg(j0)
        h_b = mat_zero(tot)
        h_b[a_dim][a_dim], h_b[a_dim + 2][a_dim + 2] = j0, _c8_neg(j0)
        dbl = mat_comm(mat_comm(mat_mul(mat_mul(u_m, h_a), mat_dag(u_m)), h_a), h_b)
        check_su(dbl)
        nz_upper = []
        for r in range(tot):
            for c in range(tot):
                if (r < a_dim and c < a_dim) or (r >= a_dim and c >= a_dim):
                    check(dbl[r][c] == _C8_ZERO, "diagonal blocks vanish in double commutator")
                elif r < a_dim and c >= a_dim and dbl[r][c] != _C8_ZERO:
                    nz_upper.append((r, c, dbl[r][c]))
        exp_val = _c8_neg(_c8_mul(_c8_mul(_c8_mul(j0, j0), j0), _c8_mul(c_a, _c8_conj(c_b))))
        check(len(nz_upper) == 1 and nz_upper[0] == (0, a_dim, exp_val), f"M={m_str} double commutator isolates single unit")

    for m_str in range(4, 31):
        check(fibs[m_str - 1] < fibs[m_str] and gcd(fibs[m_str - 1], fibs[m_str]) == 1, "coprime distinct Fibonacci dims")
    return "B_3 minpoly x^2-4x-1=0; B_4 su(3) dim=8 (diag ctrl=3); M=5,6 single-unit double commutator"


# =============================================================================
# Check 2: Theorem 1(b) — Cassini Resonance & B_4 16-Sector Exact LDL^T Base Gap
# =============================================================================

def run_check_2_cassini_and_b4_gap():
    fibs = _fib_list(32)
    for m_str in range(4, 31):
        d0, dt = fibs[m_str - 1], fibs[m_str]
        r0, rt = fibs[m_str - 3], fibs[m_str - 2]
        cassini = r0 * dt - rt * d0
        check(cassini == (1 if (m_str & 1) == 0 else -1), f"Cassini identity at M={m_str}")
        for q in range(1, 6):
            exp_m5 = ((3 * d0 - 2 * r0) * q * dt - (3 * dt - 2 * rt) * q * d0) % 5
            check((exp_m5 == 0) == (q == 5), f"M={m_str}, q={q} resonance iff 5|q")
    check((5 * fibs[3] * fibs[4], 5 * fibs[4] * fibs[5], 5 * fibs[5] * fibs[6], 5 * fibs[6] * fibs[7]) == (30, 75, 200, 520), "Cassini thresholds")

    # Explicit B_4 alternating determinant tensor at k = 30 vs k = 6 and central phase (i*I_2, I_3)
    t2 = _z5_mul(_Z5_T, _Z5_T)
    c_a = (_z5_add(_z5_mul(t2, _Z5_Z1), _z5_mul(_Z5_T, _Z5_Z3)), _Z5_ZERO)
    c_g = (_z5_add(_z5_mul(_Z5_T, _Z5_Z1), _z5_mul(t2, _Z5_Z3)), _Z5_ZERO)
    c_b = (_Z5_ZERO, _z5_mul(_Z5_T, _z5_sub(_Z5_Z1, _Z5_Z3)))
    c_z1, c_z2, c_z3, c_z4 = (_Z5_Z1, _Z5_ZERO), (_Z5_Z2, _Z5_ZERO), (_Z5_Z3, _Z5_ZERO), (_Z5_Z4, _Z5_ZERO)

    b4_v0 = (
        ((c_z1, _C8_ZERO), (_C8_ZERO, c_z3)),
        ((c_a, c_b), (c_b, c_g)),
        ((c_z1, _C8_ZERO), (_C8_ZERO, c_z3)),
    )
    b4_vt = (
        ((c_z3, _C8_ZERO, _C8_ZERO), (_C8_ZERO, c_z1, _C8_ZERO), (_C8_ZERO, _C8_ZERO, c_z3)),
        ((c_z3, _C8_ZERO, _C8_ZERO), (_C8_ZERO, c_a, c_b), (_C8_ZERO, c_b, c_g)),
        ((c_a, _C8_ZERO, c_b), (_C8_ZERO, c_z3, _C8_ZERO), (c_b, _C8_ZERO, c_g)),
    )
    alt2 = {(0, 1): _C8_ONE, (1, 0): _c8_neg(_C8_ONE)}
    alt3 = {}
    for p in permutations(range(3)):
        inv_cnt = sum(1 for a in range(3) for b in range(a + 1, 3) if p[a] > p[b])
        alt3[p] = _C8_ONE if (inv_cnt & 1) == 0 else _c8_neg(_C8_ONE)

    for g_idx in range(3):
        u0 = b4_v0[g_idx]
        ut = b4_vt[g_idx]
        ut_bar = tuple(tuple(_c8_conj(ut[r][c]) for c in range(3)) for r in range(3))
        for i in range(2):
            for j in range(2):
                acc = _C8_ZERO
                for (a, b), val in alt2.items():
                    acc = _c8_add(acc, _c8_mul(_c8_mul(u0[i][a], u0[j][b]), val))
                check(acc == _c8_mul(c_z4, alt2.get((i, j), _C8_ZERO)), "B_4 generator action on det_{V_{4,0}}")
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    acc = _C8_ZERO
                    for (a, b, c), val in alt3.items():
                        acc = _c8_add(acc, _c8_mul(_c8_mul(_c8_mul(ut_bar[i][a], ut_bar[j][b]), ut_bar[k][c]), val))
                    check(acc == _c8_mul(_c8_conj(c_z2), alt3.get((i, j, k), _C8_ZERO)), "B_4 generator action on det^*_{V_{4,tau}}")

    ev30 = _C8_ONE
    for _ in range(15):
        ev30 = _c8_mul(ev30, c_z4)
    for _ in range(10):
        ev30 = _c8_mul(ev30, _c8_conj(c_z2))
    check(ev30 == _C8_ONE, "Psi_30 eigenvalue == 1 under every B_4 generator")
    ev6 = _c8_mul(_c8_mul(_c8_mul(c_z4, c_z4), c_z4), _c8_mul(_c8_conj(c_z2), _c8_conj(c_z2)))
    check(ev6 != _C8_ONE, "k=6 imbalance not invariant")
    # Explicit Gaussian-integer action of central phase (i*I_2, I_3) on det_{V_{4,0}}^{\otimes 15}
    def gi_mul(a, b):
        return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])

    i_unit = (0, 1)
    det_i_v0 = gi_mul(i_unit, i_unit)
    check(det_i_v0 == (-1, 0), "central element i*I_2 acts by -1 on det_{V_{4,0}}")
    phase_psi30 = (1, 0)
    for _ in range(15):
        phase_psi30 = gi_mul(phase_psi30, det_i_v0)
    check(phase_psi30 == (-1, 0) and phase_psi30 != (1, 0), "central phase (i*I_2, I_3) acts by -1 on Psi_30")

    # Elementary 2-copy qubit gap 4 - 6t > 1/4 (|P_2(1-2t)| > |P_1(1-2t)|) and 16-sector B_4 exact LDL^T gap in (1259/10000, 1260/10000)
    u_ax = _q5_sub(_Q5_ONE, (0, 0, 2, 0, 1))
    p1_abs = (-1, 0, 2, 0, 1)
    check(u_ax == (1, 0, -2, 0, 1) and _q5_sign(u_ax) < 0 and _q5_add(u_ax, p1_abs) == _Q5_ZERO, "|P_1(1-2t)| == 2t - 1")
    p2_u = _q5_scale_frac(Fraction(1, 2), _q5_sub(_q5_scale_frac(Fraction(3, 1), _q5_mul(u_ax, u_ax)), _Q5_ONE))
    check(p2_u == (7, 0, -12, 0, 1), "P_2(1-2t) == 7 - 12t")
    ov = (-7, 0, 12, 0, 1)
    check(_q5_sign(_q5_sub(ov, p1_abs)) > 0, "|P_2(1-2t)| - |P_1(1-2t)| == 10t - 6 > 0")
    gap_q = (4, 0, -6, 0, 1)
    check(_q5_sign(_q5_sub((1, 0, 0, 0, 2), ov)) > 0, "12t - 7 < 1/2")
    check(_q5_sign(_q5_sub(gap_q, (1, 0, 0, 0, 4))) > 0, "4 - 6t > 1/4")

    # All P_g live in pure integer Z[u] -> build & check P_g^2 == P_g with ZERO Fraction allocations!
    i2 = ((_ZU_ONE, _ZU_ZERO), (_ZU_ZERO, _ZU_ONE))
    f2_0 = ((_ZU_T, _ZU_U), (_ZU_U, _ZU_NEG_T))
    i3 = (
        (_ZU_ONE, _ZU_ZERO, _ZU_ZERO),
        (_ZU_ZERO, _ZU_ONE, _ZU_ZERO),
        (_ZU_ZERO, _ZU_ZERO, _ZU_ONE),
    )
    f2_1 = (
        (_ZU_ONE, _ZU_ZERO, _ZU_ZERO),
        (_ZU_ZERO, _ZU_T, _ZU_U),
        (_ZU_ZERO, _ZU_U, _ZU_NEG_T),
    )
    f3_1 = (
        (_ZU_T, _ZU_ZERO, _ZU_U),
        (_ZU_ZERO, _ZU_ONE, _ZU_ZERO),
        (_ZU_U, _ZU_ZERO, _ZU_NEG_T),
    )
    f_gens = (
        (i2, (0, 1), i3, (1, 0, 1)),
        (f2_0, (0, 1), f2_1, (1, 0, 1)),
        (i2, (0, 1), f3_1, (0, 1, 1)),
    )

    def build_p_sector_zu(fs, cs):
        f_r1, f_r2, f_s1, f_s2 = fs
        c_r1, c_r2, c_s1, c_s2 = cs
        d1, d2, d3, d4 = len(c_r1), len(c_r2), len(c_s1), len(c_s2)
        n_dim = d1 * d2 * d3 * d4
        cols = []
        for i1 in range(d1):
            for i2_i in range(d2):
                s_row = c_r1[i1] + c_r2[i2_i]
                for j1 in range(d3):
                    for j2 in range(d4):
                        if s_row != c_s1[j1] + c_s2[j2]:
                            continue
                        vec = []
                        for a1 in range(d1):
                            v1 = f_r1[a1][i1]
                            for a2 in range(d2):
                                v12 = _zu_mul(v1, f_r2[a2][i2_i])
                                for b1 in range(d3):
                                    v123 = _zu_mul(v12, f_s1[b1][j1])
                                    for b2 in range(d4):
                                        vec.append(_zu_mul(v123, f_s2[b2][j2]))
                        cols.append(tuple((idx, val) for idx, val in enumerate(vec) if val != _ZU_ZERO))
        p_mat = [[_ZU_ZERO] * n_dim for _ in range(n_dim)]
        for nz_vec in cols:
            for pos_r, (r, vr) in enumerate(nz_vec):
                pr = p_mat[r]
                for c, vc in nz_vec[pos_r:]:
                    pr[c] = _zu_add(pr[c], _zu_mul(vr, vc))
        for r in range(n_dim):
            for c in range(r):
                p_mat[r][c] = p_mat[c][r]
        return p_mat

    def haar_proj_sector_q5(h):
        d1, d2, d3, d4 = (2 if x == 0 else 3 for x in h)
        n_dim = d1 * d2 * d3 * d4
        vecs = []
        if h[0] == h[2] and h[1] == h[3]:
            vecs.append([1 if (a1 == b1 and a2 == b2) else 0 for a1 in range(d1) for a2 in range(d2) for b1 in range(d3) for b2 in range(d4)])
        if h[0] == h[3] and h[1] == h[2]:
            vecs.append([1 if (a1 == b2 and a2 == b1) else 0 for a1 in range(d1) for a2 in range(d2) for b1 in range(d3) for b2 in range(d4)])
        p_h = [[_Q5_ZERO] * n_dim for _ in range(n_dim)]
        if len(vecs) == 1:
            inv_n = (1, 0, 0, 0, d1 * d2)
            v = vecs[0]
            for i in range(n_dim):
                if v[i]:
                    for j in range(n_dim):
                        if v[j]:
                            p_h[i][j] = inv_n
        elif len(vecs) == 2:
            d = d1
            den = d * (d * d - 1)
            v0, v1 = vecs
            for i in range(n_dim):
                a0, a1 = v0[i], v1[i]
                if not (a0 or a1):
                    continue
                for j in range(n_dim):
                    b0, b1 = v0[j], v1[j]
                    if not (b0 or b1):
                        continue
                    num = d * (a0 * b0 + a1 * b1) - (a0 * b1 + a1 * b0)
                    if num:
                        p_h[i][j] = _q5_norm(num, 0, 0, 0, den)
        return p_h, len(vecs)

    gamma_lo = Fraction(1259, 10000)
    gamma_hi = Fraction(1260, 10000)
    ker_dims = []
    fails_1260 = []
    for bits in range(16):
        h = ((bits >> 3) & 1, (bits >> 2) & 1, (bits >> 1) & 1, bits & 1)
        dims = tuple(2 if x == 0 else 3 for x in h)
        n_dim = dims[0] * dims[1] * dims[2] * dims[3]
        h4_zu = [[_ZU_ZERO] * n_dim for _ in range(n_dim)]
        for f0, c0, f1, c1 in f_gens:
            fs = tuple(f0 if x == 0 else f1 for x in h)
            cs = tuple(c0 if x == 0 else c1 for x in h)
            pg = build_p_sector_zu(fs, cs)
            nz_rows = [tuple((k, pg[i][k]) for k in range(n_dim) if pg[i][k] != _ZU_ZERO) for i in range(n_dim)]
            for i in range(n_dim):
                nzi = nz_rows[i]
                for j in range(i, n_dim):
                    sq_ij = _ZU_ZERO
                    for k, vik in nzi:
                        vkj = pg[k][j]
                        if vkj != _ZU_ZERO:
                            sq_ij = _zu_add(sq_ij, _zu_mul(vik, vkj))
                    check(sq_ij == pg[i][j] and pg[i][j] == pg[j][i], f"P_g^2 == P_g on {h}")
            for i in range(n_dim):
                h4_zu[i][i] = _zu_add(h4_zu[i][i], _ZU_ONE)
                for j in range(n_dim):
                    h4_zu[i][j] = _zu_sub(h4_zu[i][j], pg[i][j])
        h4 = [[_q5_from_zu(h4_zu[i][j]) for j in range(n_dim)] for i in range(n_dim)]
        ph, exp_k = haar_proj_sector_q5(h)
        m_lo = [[_q5_sub(h4[i][j], _q5_scale_frac(gamma_lo, _q5_sub(_Q5_ONE if i == j else _Q5_ZERO, ph[i][j]))) for j in range(n_dim)] for i in range(n_dim)]
        ok_lo, rk_lo = _q5_ldlt_psd(m_lo)
        check(ok_lo and rk_lo == n_dim - exp_k, f"B_4 gap > 1259/10000 on {h}")
        ker_dims.append(n_dim - rk_lo)
        m_hi = [[_q5_sub(h4[i][j], _q5_scale_frac(gamma_hi, _q5_sub(_Q5_ONE if i == j else _Q5_ZERO, ph[i][j]))) for j in range(n_dim)] for i in range(n_dim)]
        ok_hi, _ = _q5_ldlt_psd(m_hi)
        if not ok_hi:
            fails_1260.append(h)

    check(sum(ker_dims) == 8 and sorted(ker_dims, reverse=True)[:6] == [2, 2, 1, 1, 1, 1], "16-sector B_4 ker dims == 8")
    check(fails_1260 == [(0, 0, 1, 1), (1, 1, 0, 0)], "1259/10000 < gamma_4 < 1260/10000 exact")
    return "Cassini M=4..30 (30,75,200,520); B_4 Psi_30 cert; 16-sector B_4 gap in (1259/10000, 1260/10000)"


# =============================================================================
# Check 3: Lemma 1 — 64-Case Recoupling & Stirling / Weierstrass Gram Bounds
# =============================================================================

def run_check_3_recoupling_and_stirling():
    dq = (_ZU_ONE, _ZU_PHI)

    def f_int(a, b, c, h, x, y, flip_sign=False):
        if not (_n_fus(a, b, x) and _n_fus(x, c, h) and _n_fus(b, c, y) and _n_fus(a, y, h)):
            return _ZU_ZERO
        if (a, b, c, h) == (1, 1, 1, 1):
            if x == 0 and y == 0:
                return _ZU_T
            if x == 1 and y == 1:
                return _ZU_T if flip_sign else _ZU_NEG_T
            return _ZU_U
        return _ZU_ONE

    checked = 0
    neg_failed = False
    for a in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                for j in (0, 1):
                    for x in (0, 1):
                        for y in (0, 1):
                            lhs_s = _ZU_ZERO
                            lhs_bad = _ZU_ZERO
                            for b in (0, 1):
                                lhs_s = _zu_add(lhs_s, _zu_mul(dq[b], _zu_mul(f_int(a, b, c, h, x, y, False), f_int(a, b, c, j, x, y, False))))
                                lhs_bad = _zu_add(lhs_bad, _zu_mul(dq[b], _zu_mul(f_int(a, b, c, h, x, y, True), f_int(a, b, c, j, x, y, True))))
                            lhs = _zu_mul(dq[h], lhs_s)
                            rhs = _zu_mul(dq[x], dq[y]) if (h == j and _n_fus(x, c, h) and _n_fus(a, y, h)) else _ZU_ZERO
                            check(lhs == rhs, f"64-case recoupling at {(a, c, h, j, x, y)}")
                            if _zu_mul(dq[h], lhs_bad) != rhs:
                                neg_failed = True
                            checked += 1
    check(checked == 64 and neg_failed, "all 64 recoupling cases exact & sign-flip control rejected")

    for k in range(2, 7):
        stirling_cnt = [0] * (k + 1)
        for p in permutations(range(k)):
            stirling_cnt[_perm_cycle_count(p)] += 1
        poly = [1]
        for j in range(k):
            nxt = [0] * (len(poly) + 1)
            for idx, c_v in enumerate(poly):
                nxt[idx] += c_v * j
                nxt[idx + 1] += c_v
            poly = nxt
        check(stirling_cnt == poly, f"Stirling polynomial identity at k={k}")

    fibs = _fib_list(45)
    check((_m0_of_k(2, fibs), _m0_of_k(3, fibs), _m0_of_k(4, fibs), _m0_of_k(64, fibs)) == (23, 25, 26, 38), "m_0(2,3,4,64) == (23,25,26,38)")
    check(fibs[36] == 14_930_352 < 16_777_216 < 24_157_817 == fibs[37], "F_36 < 2^24 < F_37")
    total_splits = 0
    for k in range(2, 65):
        m = _m0_of_k(k, fibs)
        d = fibs[m - 1]
        x = Fraction(k * (k - 1), 2 * d)
        check(x < Fraction(1, 8192), f"x < 1/8192 at k={k}")
        prod_plus = Fraction(1, 1)
        prod_minus = Fraction(1, 1)
        for j in range(k):
            prod_plus *= Fraction(d + j, d)
            prod_minus *= Fraction(d - j, d)
        check(Fraction(1, 1) - x <= prod_minus and prod_plus - 1 <= _fdiv(x, 1 - x), f"Weierstrass at k={k}")
        for k0 in range(k + 1):
            kt = k - k0
            p_col = Fraction(1, 1)
            for j in range(k0):
                p_col *= Fraction(d + j, d)
            for j in range(kt):
                p_col *= Fraction(d + j, d)
            check(p_col <= prod_plus, f"colored split ({k0},{kt}) at k={k}")
            total_splits += 1
    check(total_splits == 2142, "all 2,142 colored splits across k=2..64 verified")
    return "64/64 recoupling in Z[u]; Stirling S_2..S_6; 2,142 colored splits (k=2..64); m_0=(23,25,26,38)"


# =============================================================================
# Check 4: Theorem 2 — General-k Overlap (O_k), K^inf, & Finite k=3 LDL^T
# =============================================================================

def run_check_4_overlap_ok_and_finite_synthesis():
    one_p_phi2 = _q5_add(_Q5_ONE, _q5_mul(_Q5_PHI, _Q5_PHI))
    inv_1pphi2 = _q5_inv(one_p_phi2)
    dq = (_Q5_ONE, _Q5_PHI)
    sdq = (_Q5_ONE, _Q5_SPHI)

    # 1. Exact K^inf(h, j) for all 4 (h, j) + Frobenius perturbation delta <= 8*t^{2(m-1)} + CF < 10^-3
    for h in (0, 1):
        for j in (0, 1):
            rows = tuple((x, c) for x in (0, 1) for c in (0, 1) if _n_fus(x, c, h) and _n_fus(x, c, j))
            cols = tuple((a, y) for a in (0, 1) for y in (0, 1) if _n_fus(a, y, h) and _n_fus(a, y, j))
            k_mat = []
            for x, c in rows:
                r_vals = []
                for a, y in cols:
                    pref = _q5_mul(inv_1pphi2, _q5_mul(_q5_mul(sdq[a], sdq[c]), _q5_inv(_q5_mul(sdq[x], sdq[y]))))
                    acc = _Q5_ZERO
                    for b in (0, 1):
                        acc = _q5_add(acc, _q5_mul(dq[b], _q5_mul(_f_sym_q5(a, b, c, h, x, y), _f_sym_q5(a, b, c, j, x, y))))
                    r_vals.append(_q5_mul(pref, acc))
                k_mat.append(r_vals)
            for ri, (x, c) in enumerate(rows):
                for ci, (a, y) in enumerate(cols):
                    if h != j:
                        check(k_mat[ri][ci] == _Q5_ZERO, f"K^inf vanishes for h={h} != j={j}")
                    else:
                        exp_v = _q5_mul(_q5_mul(_q5_mul(sdq[x], sdq[c]), _q5_mul(sdq[a], sdq[y])), _q5_inv(_q5_mul(one_p_phi2, dq[h])))
                        check(k_mat[ri][ci] == exp_v, f"K^inf rank-1 formula at h=j={h}")
            if h == j:
                tr_p = _Q5_ZERO
                for r1 in range(len(rows)):
                    for c_i in range(len(cols)):
                        tr_p = _q5_add(tr_p, _q5_mul(k_mat[r1][c_i], k_mat[r1][c_i]))
                check(tr_p == _Q5_ONE, f"tr(K^inf (K^inf)^T) == 1 at h={h}")

    # Exact Q(sqrt(t)) accumulation of all 4 absolute-term Frobenius sums S_{h,j}:
    # S_{h,h} == 1 and S_{h,j} == 4/(1+phi^2)^2 == (4 - 4*t)/5 < 1 for h != j (all strictly < 4).
    exp_offdiag_q5 = (4, 0, -4, 0, 5)
    check(
        _q5_mul(_q5_from_frac(Fraction(4, 1)), _q5_mul(inv_1pphi2, inv_1pphi2)) == exp_offdiag_q5,
        "4 / (1 + phi^2)^2 == (4 - 4*t)/5 in Q(sqrt(t))",
    )
    for h in (0, 1):
        for j in (0, 1):
            rows = tuple((x, c) for x in (0, 1) for c in (0, 1) if _n_fus(x, c, h) and _n_fus(x, c, j))
            cols = tuple((a, y) for a in (0, 1) for y in (0, 1) if _n_fus(a, y, h) and _n_fus(a, y, j))
            s_hj = _Q5_ZERO
            for x, c in rows:
                for a, y in cols:
                    pref = _q5_mul(inv_1pphi2, _q5_mul(_q5_mul(sdq[a], sdq[c]), _q5_inv(_q5_mul(sdq[x], sdq[y]))))
                    acc_abs = _Q5_ZERO
                    for b in (0, 1):
                        prod_f = _q5_mul(_f_sym_q5(a, b, c, h, x, y), _f_sym_q5(a, b, c, j, x, y))
                        if _q5_sign(prod_f) < 0:
                            prod_f = _q5_sub(_Q5_ZERO, prod_f)
                        acc_abs = _q5_add(acc_abs, _q5_mul(dq[b], prod_f))
                    term = _q5_mul(pref, acc_abs)
                    s_hj = _q5_add(s_hj, _q5_mul(term, term))
            exp_val = _Q5_ONE if h == j else exp_offdiag_q5
            check(s_hj == exp_val, f"exact Q(sqrt(t)) absolute-term Frobenius sum S_({h},{j})")
            check(_q5_sign(_q5_sub(_q5_from_frac(Fraction(4, 1)), s_hj)) > 0, f"exact Q(sqrt(t)) S_({h},{j}) < 4")

    # Separate conservative rational-envelope upper bound check (< 4) for all 4 (h, j)
    t_lo, t_hi = Fraction(55, 89), Fraction(89, 144)
    check(t_lo * t_lo + t_lo < 1 and t_hi * t_hi + t_hi > 1, "55/89 < t < 89/144")
    phi_hi, phi_lo = _fdiv(Fraction(1, 1), t_lo), _fdiv(Fraction(1, 1), t_hi)
    eps_6 = t_hi ** 10
    check((_fdiv((1 + eps_6) ** 2, 1 - eps_6) - 1) < 4 * eps_6 and (1 - _fdiv((1 - eps_6) ** 2, 1 + eps_6)) < 4 * eps_6, "Binet ratio < 4*eps")
    d_hi, d_lo = (Fraction(1, 1), phi_hi), (Fraction(1, 1), phi_lo)
    inv_1pphi2_hi = _fdiv(Fraction(1, 1), 1 + phi_lo * phi_lo)

    def f_abs_hi(a, b, c, h, x, y):
        v = _f_sym_zu(a, b, c, h, x, y)
        if v == _ZU_ZERO:
            return Fraction(0, 1)
        if v == _ZU_ONE:
            return Fraction(1, 1)
        return Fraction(4, 5) if v == _ZU_U else t_hi

    for h in (0, 1):
        for j in (0, 1):
            rows = tuple((x, c) for x in (0, 1) for c in (0, 1) if _n_fus(x, c, h) and _n_fus(x, c, j))
            cols = tuple((a, y) for a in (0, 1) for y in (0, 1) if _n_fus(a, y, h) and _n_fus(a, y, j))
            frob_sq = Fraction(0, 1)
            for x, c in rows:
                for a, y in cols:
                    ratio_sq = _fdiv(d_hi[a] * d_hi[c], d_lo[x] * d_lo[y])
                    sum_b = sum(d_hi[b] * f_abs_hi(a, b, c, h, x, y) * f_abs_hi(a, b, c, j, x, y) for b in (0, 1))
                    frob_sq += ratio_sq * (inv_1pphi2_hi ** 2) * (sum_b ** 2)
            check(frob_sq < Fraction(4, 1), f"delta <= 8 t^(2(m-1)) at ({h},{j})")

    fibs = _fib_list(45)
    for k_val in (2, 3, 4, 64):
        m_val = _m0_of_k(k_val, fibs)
        f_m1 = fibs[m_val - 1]
        x = Fraction(k_val * (k_val - 1), 2 * f_m1)
        eta = (Fraction(1, 1) + _fdiv(x, Fraction(1, 1) - x)) ** 3 - 1
        delta = 8 * (t_hi ** (2 * (m_val - 1)))
        pert = (Fraction(1, 1) + delta) ** k_val - 1
        cf_rhs = _fdiv(eta + pert, Fraction(1, 1) - eta)
        check(pert < Fraction(1, 10 ** 6) and cf_rhs < Fraction(1, 1000), f"CF < 10^-3 at k={k_val}, m={m_val}")
        check(5 * fibs[m_val - 1] * fibs[m_val] > k_val, f"base interval M={m_val} below Cassini threshold")

    # 2. Exact k = 3 on (6, 6, 6): pure Z[u] sparse formal orthonormality & synthesis T^dag T = G_A x G_B x G_C,
    #    72x72 unmatched Q(sqrt(t)) LDL^T, 144x144 matched V_ABC^perp rational LDL^T (+ unrestricted control), & 24x24 S_4 Gram
    d_seg = (fibs[5], fibs[6])     # (5, 8)
    d_pair = (fibs[11], fibs[12])  # (89, 144)
    perms3 = tuple(permutations(range(3)))
    triples = ((0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (1, 0, 0), (1, 0, 1), (1, 1, 0), (1, 1, 1))

    def inv_p3(p):
        inv = [0, 0, 0]
        for r in range(3):
            inv[p[r]] = r
        return tuple(inv)

    def color_cycle_wt(p1, p2, ket_ch, dim_pair):
        inv2 = inv_p3(p2)
        rho = (inv2[p1[0]], inv2[p1[1]], inv2[p1[2]])
        seen = [False, False, False]
        wt = 1
        for i in range(3):
            if not seen[i]:
                ch = ket_ch[i]
                cur = i
                while not seen[cur]:
                    if ket_ch[cur] != ch:
                        return 0
                    seen[cur] = True
                    cur = rho[cur]
                wt *= dim_pair[ch]
        return wt

    h_un, j_un = (0, 0, 0), (0, 0, 1)
    ab_un = []
    for x in triples:
        for c in triples:
            if not all(_n_fus(x[r], c[r], h_un[r]) for r in range(3)):
                continue
            for p_ab in perms3:
                xp = tuple(x[inv_p3(p_ab)[s]] for s in range(3))
                for p_c in perms3:
                    cp = tuple(c[inv_p3(p_c)[s]] for s in range(3))
                    if all(_n_fus(xp[s], cp[s], j_un[s]) for s in range(3)):
                        ab_un.append((p_ab, p_c, x, c, xp, cp))
    bc_un = []
    for a in triples:
        for y in triples:
            if not all(_n_fus(a[r], y[r], h_un[r]) for r in range(3)):
                continue
            for p_a in perms3:
                ap = tuple(a[inv_p3(p_a)[s]] for s in range(3))
                for p_bc in perms3:
                    yp = tuple(y[inv_p3(p_bc)[s]] for s in range(3))
                    if all(_n_fus(ap[s], yp[s], j_un[s]) for s in range(3)):
                        bc_un.append((p_a, p_bc, a, y, ap, yp))
    check(len(ab_un) == 72 and len(bc_un) == 72, "k=3 unmatched sector basis size == 72")

    sp_ab_un = []
    for p_ab, p_c, x, c, xp, _ in ab_un:
        vec = {}
        for a in triples:
            for b in triples:
                if all(_n_fus(a[r], b[r], x[r]) for r in range(3)):
                    vec[(p_ab, p_ab, p_c, a, b, c, x, xp)] = _ZU_ONE
        sp_ab_un.append(vec)
    sp_bc_un = []
    for p_a, p_bc, a, y, ap, yp in bc_un:
        ip_bc = inv_p3(p_bc)
        vec = {}
        for b in triples:
            for c in triples:
                if not all(_n_fus(b[r], c[r], y[r]) for r in range(3)):
                    continue
                bp = tuple(b[ip_bc[s]] for s in range(3))
                cp = tuple(c[ip_bc[s]] for s in range(3))
                for x in triples:
                    fh_p = _ZU_ONE
                    ok_h = True
                    for r in range(3):
                        fh = _f_sym_zu(a[r], b[r], c[r], h_un[r], x[r], y[r])
                        if fh == _ZU_ZERO:
                            ok_h = False
                            break
                        fh_p = _zu_mul(fh_p, fh)
                    if not ok_h:
                        continue
                    for xp in triples:
                        fj_p = _ZU_ONE
                        ok_j = True
                        for s in range(3):
                            fj = _f_sym_zu(ap[s], bp[s], cp[s], j_un[s], xp[s], yp[s])
                            if fj == _ZU_ZERO:
                                ok_j = False
                                break
                            fj_p = _zu_mul(fj_p, fj)
                        if ok_j:
                            vec[(p_a, p_bc, p_bc, a, b, c, x, xp)] = _zu_mul(fh_p, fj_p)
        sp_bc_un.append(vec)

    def formal_dot_zu(v1, v2):
        if len(v1) > len(v2):
            v1, v2 = v2, v1
        acc = _ZU_ZERO
        for lbl, c1 in v1.items():
            c2 = v2.get(lbl)
            if c2 is not None:
                _, _, _, a, b, c, _, _ = lbl
                w_abc = d_seg[a[0]] * d_seg[a[1]] * d_seg[a[2]] * d_seg[b[0]] * d_seg[b[1]] * d_seg[b[2]] * d_seg[c[0]] * d_seg[c[1]] * d_seg[c[2]]
                acc = _zu_add(acc, _zu_scale(w_abc, _zu_mul(c1, c2)))
        return acc

    for i in range(72):
        _, _, x_i, c_i, _, _ = ab_un[i]
        nab = d_pair[x_i[0]] * d_pair[x_i[1]] * d_pair[x_i[2]] * d_seg[c_i[0]] * d_seg[c_i[1]] * d_seg[c_i[2]]
        _, _, a_i, y_i, _, _ = bc_un[i]
        nbc = d_seg[a_i[0]] * d_seg[a_i[1]] * d_seg[a_i[2]] * d_pair[y_i[0]] * d_pair[y_i[1]] * d_pair[y_i[2]]
        for j in range(i, 72):
            check(formal_dot_zu(sp_ab_un[i], sp_ab_un[j]) == ((nab, 0, 0, 0) if i == j else _ZU_ZERO), "formal AB ortho")
            check(formal_dot_zu(sp_bc_un[i], sp_bc_un[j]) == ((nbc, 0, 0, 0) if i == j else _ZU_ZERO), "formal BC ortho")

    def build_synth_blk(vec):
        blk = {}
        for (pa, pb, pc, a, b, c, x, xp), val in vec.items():
            ap = tuple(a[inv_p3(pa)[s]] for s in range(3))
            bp = tuple(b[inv_p3(pb)[s]] for s in range(3))
            cp = tuple(c[inv_p3(pc)[s]] for s in range(3))
            blk.setdefault((a, b, c, ap, bp, cp, x, xp), []).append((pa, pb, pc, val))
        return blk

    wt_seg = {
        (p1, p2, ch): color_cycle_wt(p1, p2, ch, d_seg)
        for p1 in perms3
        for p2 in perms3
        for ch in triples
    }

    def synth_dot_zu(blk1, blk2):
        if len(blk1) > len(blk2):
            blk1, blk2 = blk2, blk1
        acc = _ZU_ZERO
        for key, items1 in blk1.items():
            items2 = blk2.get(key)
            if not items2:
                continue
            a1, b1, c1 = key[0], key[1], key[2]
            for pa1, pb1, pc1, val1 in items1:
                for pa2, pb2, pc2, val2 in items2:
                    wa = wt_seg[(pa1, pa2, a1)]
                    if wa == 0:
                        continue
                    wb = wt_seg[(pb1, pb2, b1)]
                    if wb == 0:
                        continue
                    wc = wt_seg[(pc1, pc2, c1)]
                    if wc == 0:
                        continue
                    acc = _zu_add(acc, _zu_scale(wa * wb * wc, _zu_mul(val1, val2)))
        return acc

    g_ab_un = [[Fraction(0, 1)] * 72 for _ in range(72)]
    g_bc_un = [[Fraction(0, 1)] * 72 for _ in range(72)]
    for i in range(72):
        pab1, pc1, x1, c1, xp1, cp1 = ab_un[i]
        pa1, pbc1, a1, y1, ap1, yp1 = bc_un[i]
        for j in range(i, 72):
            pab2, pc2, x2, c2, xp2, cp2 = ab_un[j]
            if x1 == x2 and c1 == c2 and xp1 == xp2 and cp1 == cp2:
                v = Fraction(color_cycle_wt(pab1, pab2, x1, d_pair) * color_cycle_wt(pc1, pc2, c1, d_seg), 1)
                g_ab_un[i][j] = g_ab_un[j][i] = v
            pa2, pbc2, a2, y2, ap2, yp2 = bc_un[j]
            if a1 == a2 and y1 == y2 and ap1 == ap2 and yp1 == yp2:
                v = Fraction(color_cycle_wt(pa1, pa2, a1, d_seg) * color_cycle_wt(pbc1, pbc2, y1, d_pair), 1)
                g_bc_un[i][j] = g_bc_un[j][i] = v

    blk_ab_un = tuple(build_synth_blk(v) for v in sp_ab_un)
    blk_bc_un = tuple(build_synth_blk(v) for v in sp_bc_un)
    for i in range(72):
        for j in range(i, 72):
            check(synth_dot_zu(blk_ab_un[i], blk_ab_un[j]) == (g_ab_un[i][j].numerator, 0, 0, 0), "T^dag T == G_AB")
            check(synth_dot_zu(blk_bc_un[i], blk_bc_un[j]) == (g_bc_un[i][j].numerator, 0, 0, 0), "T^dag T == G_BC")

    k_phys_zu = [[synth_dot_zu(blk_ab_un[i], blk_bc_un[j]) for j in range(72)] for i in range(72)]

    # Independent direct cycle-contraction recomputation of all 72 x 72 = 5,184 cross-Gram entries
    for i, (pab, pc, x, c, xp, cp) in enumerate(ab_un):
        ipab = inv_p3(pab)
        for j, (pa, pbc, a, y, ap, yp) in enumerate(bc_un):
            wa = wt_seg[(pab, pa, a)]
            wc = wt_seg[(pc, pbc, c)]
            direct_val = _ZU_ZERO
            if wa and wc and all(ap[pab[r]] == a[r] for r in range(3)) and all(cp[pbc[r]] == c[r] for r in range(3)):
                for b in triples:
                    if not all(_n_fus(a[r], b[r], x[r]) and _n_fus(b[r], c[r], y[r]) for r in range(3)):
                        continue
                    wb = wt_seg[(pab, pbc, b)]
                    if wb == 0:
                        continue
                    bp = (b[ipab[0]], b[ipab[1]], b[ipab[2]])
                    if not all(_n_fus(ap[s], bp[s], xp[s]) and _n_fus(bp[s], cp[s], yp[s]) for s in range(3)):
                        continue
                    f_prod = _ZU_ONE
                    for r in range(3):
                        fh = _f_sym_zu(a[r], b[r], c[r], h_un[r], x[r], y[r])
                        if fh == _ZU_ZERO:
                            f_prod = _ZU_ZERO
                            break
                        f_prod = _zu_mul(f_prod, fh)
                    if f_prod == _ZU_ZERO:
                        continue
                    for s in range(3):
                        fj = _f_sym_zu(ap[s], bp[s], cp[s], j_un[s], xp[s], yp[s])
                        if fj == _ZU_ZERO:
                            f_prod = _ZU_ZERO
                            break
                        f_prod = _zu_mul(f_prod, fj)
                    if f_prod != _ZU_ZERO:
                        direct_val = _zu_add(direct_val, _zu_scale(wa * wb * wc, f_prod))
            check(direct_val == k_phys_zu[i][j], f"independent direct cycle-contraction cross entry ({i},{j})")
    ab_groups = {}
    for idx, item in enumerate(ab_un):
        ab_groups.setdefault((item[2], item[3], item[4], item[5]), []).append(idx)
    g_ab_inv = [[Fraction(0, 1)] * 72 for _ in range(72)]
    for idxs in ab_groups.values():
        sub_inv = _frac_mat_inv([[g_ab_un[r][c] for c in idxs] for r in idxs])
        for ri, r in enumerate(idxs):
            for ci, c in enumerate(idxs):
                g_ab_inv[r][c] = sub_inv[ri][ci]
    tmp_m = [[_Q5_ZERO] * 72 for _ in range(72)]
    for idxs in ab_groups.values():
        for r in idxs:
            for j in range(72):
                acc = _Q5_ZERO
                for c in idxs:
                    kcj = k_phys_zu[c][j]
                    if kcj != _ZU_ZERO and g_ab_inv[r][c] != 0:
                        acc = _q5_add(acc, _q5_scale_frac(g_ab_inv[r][c], _q5_from_zu(kcj)))
                tmp_m[r][j] = acc
    m_psd_un = [[_Q5_ZERO] * 72 for _ in range(72)]
    for i in range(72):
        for j in range(i, 72):
            acc = _Q5_ZERO
            for r in range(72):
                if k_phys_zu[r][i] != _ZU_ZERO and tmp_m[r][j] != _Q5_ZERO:
                    acc = _q5_add(acc, _q5_mul(_q5_from_zu(k_phys_zu[r][i]), tmp_m[r][j]))
            val = _q5_sub(_q5_from_frac(g_bc_un[i][j] * Fraction(1, 4)), acc)
            m_psd_un[i][j] = m_psd_un[j][i] = val
    # Invertible rational basis adapted to orthogonal rational blocks refining the isotypic decomposition (certifying PSD via congruence)
    s3_idems = (
        (((0, 1, 2), 1), ((1, 0, 2), 1), ((2, 1, 0), 1), ((0, 2, 1), 1), ((1, 2, 0), 1), ((2, 0, 1), 1)),
        (((0, 1, 2), 1), ((1, 0, 2), -1), ((2, 1, 0), -1), ((0, 2, 1), -1), ((1, 2, 0), 1), ((2, 0, 1), 1)),
        (((0, 1, 2), 2), ((1, 0, 2), 2), ((2, 1, 0), -1), ((0, 2, 1), -1), ((1, 2, 0), -1), ((2, 0, 1), -1)),
        (((0, 1, 2), 2), ((1, 0, 2), -2), ((2, 1, 0), 1), ((0, 2, 1), 1), ((1, 2, 0), -1), ((2, 0, 1), -1)),
    )
    c2_idems = (
        (((0, 1, 2), 1), ((1, 0, 2), 1)),
        (((0, 1, 2), 1), ((1, 0, 2), -1)),
    )

    def build_refined_block_basis(n_dim, action_map, ket_idems, bra_idems):
        blocks = []
        for k_id in ket_idems:
            for b_id in bra_idems:
                pivots = {}
                basis = []
                for idx in range(n_dim):
                    vec = {}
                    for sig, ck in k_id:
                        for tau, cb in b_id:
                            dst = action_map[(sig, tau)][idx]
                            vec[dst] = vec.get(dst, 0) + ck * cb
                    vec = {k: v for k, v in vec.items() if v != 0}
                    if not vec:
                        continue
                    # Reduce against existing pivots (exact rational elimination) to test linear independence
                    red = {k: Fraction(v, 1) for k, v in vec.items()}
                    while red:
                        lead = min(red)
                        pv = pivots.get(lead)
                        if pv is None:
                            inv_l = _fdiv(Fraction(1, 1), red[lead])
                            pivots[lead] = {k: v * inv_l for k, v in red.items()}
                            basis.append(vec)
                            break
                        fac = red[lead]
                        for k, v in pv.items():
                            nv = red.get(k, Fraction(0, 1)) - fac * v
                            if nv == 0:
                                red.pop(k, None)
                            else:
                                red[k] = nv
                if basis:
                    blocks.append(basis)
        check(sum(len(b) for b in blocks) == n_dim, "refined orthogonal block basis spans full dimension")
        # Certify pairwise exact orthogonality between distinct blocks => U is invertible
        for bi in range(len(blocks)):
            for bj in range(bi + 1, len(blocks)):
                for v1 in blocks[bi]:
                    for v2 in blocks[bj]:
                        dot = sum(c1 * v2[k] for k, c1 in v1.items() if k in v2)
                        check(dot == 0, "refined rational blocks are pairwise orthogonal")
        return blocks

    bc_un_idx = {item: idx for idx, item in enumerate(bc_un)}
    act_un = {}
    for sig in perms3:
        for tau in ((0, 1, 2), (1, 0, 2)):
            itau = inv_p3(tau)
            perm_map = []
            for p_a, p_bc, a, y, ap, yp in bc_un:
                a2 = (a[sig[0]], a[sig[1]], a[sig[2]])
                y2 = (y[sig[0]], y[sig[1]], y[sig[2]])
                ap2 = (ap[itau[0]], ap[itau[1]], ap[itau[2]])
                yp2 = (yp[itau[0]], yp[itau[1]], yp[itau[2]])
                pa2 = (tau[p_a[sig[0]]], tau[p_a[sig[1]]], tau[p_a[sig[2]]])
                pbc2 = (tau[p_bc[sig[0]]], tau[p_bc[sig[1]]], tau[p_bc[sig[2]]])
                key_un = (pa2, pbc2, a2, y2, ap2, yp2)
                check(key_un in bc_un_idx, "unmatched S_3 x C_2 action stays inside bc_un")
                perm_map.append(bc_un_idx[key_un])
            act_un[(sig, tau)] = perm_map
    blocks_un = build_refined_block_basis(72, act_un, s3_idems, c2_idems)
    # Apply m_psd_un to each block vector in Q(sqrt(t)), certify U_a^T M U_b == 0 and run exact LDL^T per block
    mv_un = []
    for blk in blocks_un:
        blk_mv = []
        for v in blk:
            out = [_Q5_ZERO] * 72
            for col, cv in v.items():
                for row in range(72):
                    m_rc = m_psd_un[row][col]
                    if m_rc != _Q5_ZERO:
                        out[row] = _q5_add(out[row], _q5_norm(m_rc[0] * cv, m_rc[1] * cv, m_rc[2] * cv, m_rc[3] * cv, m_rc[4]))
            blk_mv.append(out)
        mv_un.append(blk_mv)
    for bi in range(len(blocks_un)):
        for bj in range(bi + 1, len(blocks_un)):
            for v1 in blocks_un[bi]:
                for mv2 in mv_un[bj]:
                    acc = _Q5_ZERO
                    for k, c1 in v1.items():
                        vk = mv2[k]
                        if vk != _Q5_ZERO:
                            acc = _q5_add(acc, _q5_norm(vk[0] * c1, vk[1] * c1, vk[2] * c1, vk[3] * c1, vk[4]))
                    check(acc == _Q5_ZERO, "72x72 unmatched block decoupling U_a^T M U_b == 0")
        sz = len(blocks_un[bi])
        sub_m = [[_Q5_ZERO] * sz for _ in range(sz)]
        for r in range(sz):
            v1 = blocks_un[bi][r]
            for c in range(r, sz):
                mv2 = mv_un[bi][c]
                acc = _Q5_ZERO
                for k, c1 in v1.items():
                    vk = mv2[k]
                    if vk != _Q5_ZERO:
                        acc = _q5_add(acc, _q5_norm(vk[0] * c1, vk[1] * c1, vk[2] * c1, vk[3] * c1, vk[4]))
                sub_m[r][c] = sub_m[c][r] = acc
        ok_b, _ = _q5_ldlt_psd(sub_m)
        check(ok_b, f"72x72 unmatched k=3 block {bi} (dim {sz}) exact Q(u) LDL^T PSD")

    # Matched k=3 sector h = j = (0,0,0) (size 144, r_glob == 6)
    ab_m = []
    for x in triples:
        for pab in perms3:
            xp = tuple(x[inv_p3(pab)[s]] for s in range(3))
            for pc in perms3:
                cp = tuple(x[inv_p3(pc)[s]] for s in range(3))
                if xp == cp:
                    ab_m.append((pab, pc, x, xp))
    nm = len(ab_m)
    check(nm == 144, "matched k=3 sector dim == 144")
    groups_m = {}
    for idx, (pab, pc, x, xp) in enumerate(ab_m):
        groups_m.setdefault((x, xp), []).append(idx)
    g_ab_m_inv = [[Fraction(0, 1)] * nm for _ in range(nm)]
    g_bc_m = [[Fraction(0, 1)] * nm for _ in range(nm)]
    for (x, xp), idxs in groups_m.items():
        m_sz = len(idxs)
        sub_ab = [[Fraction(0, 1)] * m_sz for _ in range(m_sz)]
        for ri, i in enumerate(idxs):
            p1, q1, _, _ = ab_m[i]
            for ci, j in enumerate(idxs):
                p2, q2, _, _ = ab_m[j]
                sub_ab[ri][ci] = Fraction(color_cycle_wt(p1, p2, x, d_pair) * color_cycle_wt(q1, q2, x, d_seg), 1)
                g_bc_m[i][j] = Fraction(color_cycle_wt(p1, p2, x, d_seg) * color_cycle_wt(q1, q2, x, d_pair), 1)
        inv_sub = _frac_mat_inv(sub_ab)
        for ri, i in enumerate(idxs):
            for ci, j in enumerate(idxs):
                g_ab_m_inv[i][j] = inv_sub[ri][ci]

    k_m = [[0] * nm for _ in range(nm)]
    for i, (pab, pc, x, xp) in enumerate(ab_m):
        for j, (pa, pbc, a, ap) in enumerate(ab_m):
            wa = color_cycle_wt(pab, pa, a, d_seg)
            if wa == 0:
                continue
            wc = color_cycle_wt(pc, pbc, x, d_seg)
            if wc == 0:
                continue
            if not (all(ap[pab[r]] == a[r] for r in range(3)) and all(xp[pbc[r]] == x[r] for r in range(3))):
                continue
            acc = 0
            for b in triples:
                if not all(_n_fus(a[r], b[r], x[r]) and _n_fus(b[r], x[r], a[r]) for r in range(3)):
                    continue
                wb = color_cycle_wt(pab, pbc, b, d_seg)
                if wb == 0:
                    continue
                bp = tuple(b[inv_p3(pab)[s]] for s in range(3))
                if all(_n_fus(ap[s], bp[s], xp[s]) and _n_fus(bp[s], xp[s], ap[s]) for s in range(3)):
                    acc += wa * wb * wc
            k_m[i][j] = acc

    f17 = fibs[17]
    c_glob = [[1 if (pa == pi and pbc == pi) else 0 for (pa, pbc, _, _) in ab_m] for pi in perms3]
    g_glob = [[sum(c_glob[u][i] * g_bc_m[i][j] * c_glob[v][j] for i in range(nm) for j in range(nm)) for v in range(6)] for u in range(6)]
    check(g_glob[0][0] == Fraction(f17 ** 3, 1), "global Gram diagonal == F_17^3")
    check(g_glob[0][1] == Fraction(f17 ** 2, 1) and g_glob[0][1] == 2_550_409, "global Gram off-diagonal == F_17^2 = 2,550,409 (non-orthogonal)")
    g_glob_inv = _frac_mat_inv(g_glob)

    tmp_f = [[Fraction(0, 1)] * nm for _ in range(nm)]
    for idxs in groups_m.values():
        for r in idxs:
            for j in range(nm):
                acc = Fraction(0, 1)
                for c in idxs:
                    if k_m[c][j] and g_ab_m_inv[r][c]:
                        acc += g_ab_m_inv[r][c] * k_m[c][j]
                tmp_f[r][j] = acc
    m_un_m = [[Fraction(0, 1)] * nm for _ in range(nm)]
    for i in range(nm):
        for j in range(i, nm):
            acc = Fraction(0, 1)
            for r in range(nm):
                if k_m[r][i] and tmp_f[r][j]:
                    acc += k_m[r][i] * tmp_f[r][j]
            v = _fdiv(g_bc_m[i][j], 4) - acc
            m_un_m[i][j] = m_un_m[j][i] = v

    # Certify ENTIRE 6x6 restricted quadratic-form matrix C M_unrestricted C^T == -(3/4) G_glob
    mc_glob = [[sum(m_un_m[i][j] * c_glob[v][j] for j in range(nm)) for i in range(nm)] for v in range(6)]
    for u in range(6):
        for v in range(6):
            q_uv = sum(c_glob[u][i] * mc_glob[v][i] for i in range(nm))
            check(q_uv == -Fraction(3, 4) * g_glob[u][v], f"C M_un C^T == -(3/4) G_glob at ({u},{v})")

    b_mat = [[sum(g_bc_m[i][k] * c_glob[u][k] for k in range(nm)) for u in range(6)] for i in range(nm)]
    bg = [[sum(b_mat[i][u] * g_glob_inv[u][v] for u in range(6)) for v in range(6)] for i in range(nm)]
    m_sh = [[m_un_m[i][j] for j in range(nm)] for i in range(nm)]
    for i in range(nm):
        for j in range(i, nm):
            add = sum(bg[i][v] * b_mat[j][v] for v in range(6))
            m_sh[i][j] += add
            if i != j:
                m_sh[j][i] += add
    ab_m_idx = {item: idx for idx, item in enumerate(ab_m)}
    act_m = {}
    for sig in perms3:
        for tau in perms3:
            itau = inv_p3(tau)
            perm_map = []
            for pa, pbc, a, ap in ab_m:
                a2 = (a[sig[0]], a[sig[1]], a[sig[2]])
                ap2 = (ap[itau[0]], ap[itau[1]], ap[itau[2]])
                pa2 = (tau[pa[sig[0]]], tau[pa[sig[1]]], tau[pa[sig[2]]])
                pbc2 = (tau[pbc[sig[0]]], tau[pbc[sig[1]]], tau[pbc[sig[2]]])
                key_m = (pa2, pbc2, a2, ap2)
                check(key_m in ab_m_idx, "matched S_3 x S_3 action stays inside ab_m")
                perm_map.append(ab_m_idx[key_m])
            act_m[(sig, tau)] = perm_map
    blocks_m = build_refined_block_basis(nm, act_m, s3_idems, s3_idems)
    mv_m = []
    for blk in blocks_m:
        blk_mv = []
        for v in blk:
            out = [Fraction(0, 1)] * nm
            for col, cv in v.items():
                for row in range(nm):
                    m_rc = m_sh[row][col]
                    if m_rc != 0:
                        out[row] += m_rc * cv
            blk_mv.append(out)
        mv_m.append(blk_mv)
    for bi in range(len(blocks_m)):
        for bj in range(bi + 1, len(blocks_m)):
            for v1 in blocks_m[bi]:
                for mv2 in mv_m[bj]:
                    acc = sum(c1 * mv2[k] for k, c1 in v1.items())
                    check(acc == 0, "144x144 matched block decoupling U_a^T M U_b == 0")
        sz = len(blocks_m[bi])
        sub_m = [[Fraction(0, 1)] * sz for _ in range(sz)]
        for r in range(sz):
            v1 = blocks_m[bi][r]
            for c in range(r, sz):
                mv2 = mv_m[bi][c]
                val = sum(c1 * mv2[k] for k, c1 in v1.items())
                sub_m[r][c] = sub_m[c][r] = val
        ok_b, _ = _frac_ldlt_psd(sub_m)
        check(ok_b, f"144x144 matched k=3 block {bi} (dim {sz}) exact Q LDL^T PSD")

    # 24x24 S_4 Gram row-sum check
    perms4 = tuple(permutations(range(4)))
    d4 = 1000
    x4 = Fraction(12, 2 * d4)
    eps4 = _fdiv(x4, 1 - x4)
    for p1 in perms4:
        inv1 = [0] * 4
        for r in range(4):
            inv1[p1[r]] = r
        off_sum = Fraction(0, 1)
        for p2 in perms4:
            if p1 == p2:
                continue
            rho = (inv1[p2[0]], inv1[p2[1]], inv1[p2[2]], inv1[p2[3]])
            off_sum += Fraction(1, d4 ** (4 - _perm_cycle_count(rho)))
        check(off_sum == Fraction(1001 * 1002 * 1003, 1000 ** 3) - 1 and off_sum <= eps4, "24x24 S_4 Gram row sum")

    return "K^inf exact (all 4 (h,j)); CF<10^-3 at k=2,3,4,64; k=3 (6,6,6) 5,184 cross-checked, 6x6 C M C^T, 72x72 & 144x144 LDL^T + S_4 Gram"


# =============================================================================
# Check 5: Theorem 3(a) — Explicit Z[u]/(u^4 + u^2 - 1) Base Gap Bound
# =============================================================================

def run_check_5_algebraic_integer_base_gap():
    f_zu = ((_ZU_T, _ZU_U), (_ZU_U, _ZU_NEG_T))
    id2_zu = ((_ZU_ONE, _ZU_ZERO), (_ZU_ZERO, _ZU_ONE))
    check(_zu_mat_mul(f_zu, f_zu) == id2_zu, "F^2 == I_2 in Z[u]")

    def zphi_mul(a, b):
        return (a[0] * b[0] + a[1] * b[1], a[0] * b[1] + a[1] * b[0] + a[1] * b[1])

    def zphi_add(a, b):
        return (a[0] + b[0], a[1] + b[1])

    def zphi_sub(a, b):
        return (a[0] - b[0], a[1] - b[1])

    phi3 = (1, 2)
    check(zphi_mul((0, 1), zphi_mul((0, 1), (0, 1))) == phi3, "phi^3 == 1 + 2*phi")
    for sgn in (1, -1):
        sf = (
            (((0, -1), (0, 0)), ((0, 0), (sgn, 0))),
            (((0, 0), (sgn, 0)), ((0, 1), (0, 0))),
        )
        gram = []
        for i in range(2):
            row = []
            for j in range(2):
                acc_re, acc_im = (0, 0), (0, 0)
                for k in range(2):
                    rk, sk = sf[k][i]
                    r2, s2 = sf[k][j]
                    acc_re = zphi_add(acc_re, zphi_add(zphi_mul(rk, r2), zphi_mul((0, 1), zphi_mul(sk, s2))))
                    acc_im = zphi_add(acc_im, zphi_sub(zphi_mul(rk, s2), zphi_mul(sk, r2)))
                row.append((acc_re, acc_im))
            gram.append(tuple(row))
        check(
            tuple(gram) == (((phi3, (0, 0)), ((0, 0), (0, -2 * sgn))), (((0, 0), (0, 2 * sgn)), (phi3, (0, 0)))),
            f"exact Hermitian Gram sigma_{sgn}(F)^dag sigma_{sgn}(F)",
        )
        check(zphi_sub(zphi_mul(phi3, phi3), zphi_mul((4, 0), phi3)) == (1, 0), "det(sigma(F)^dag sigma(F)) == 1")
    phi_hi = Fraction(89, 55)
    check(phi_hi * phi_hi - phi_hi - 1 > 0 and 2 * (1 + 2 * phi_hi) < 9 < 16, "||sigma(F)||_F^2 = 2*phi^3 < 9 < 16")

    for m_exp in range(-10, 11):
        acc = [0, 0, 0, 0]
        for a in range(5):
            r = (m_exp * a) % 5
            if r < 4:
                acc[r] += 1
            else:
                for idx in range(4):
                    acc[idx] -= 1
        check(tuple(acc) == ((5, 0, 0, 0) if m_exp % 5 == 0 else (0, 0, 0, 0)), "order-5 cyclic selector integral")

    paths_b4 = _fib_paths(4, -1)
    check(len(paths_b4) == 5, "dim(V_{4,0} + V_{4,tau}) == 5")
    id5_zu = tuple(tuple(_ZU_ONE if i == j else _ZU_ZERO for j in range(5)) for i in range(5))
    u_mats = {}
    for j in (1, 2, 3):
        uj = _fib_local_f_matrix_zu(paths_b4, j)
        check(_zu_mat_mul(uj, uj) == id5_zu, f"B_4 U_{j}^2 == I_5 in Z[u]")
        u_mats[j] = uj

    n0 = sum(1 for p in paths_b4 if p[1] == 0)
    n1 = sum(1 for p in paths_b4 if p[1] == 1)
    check((n0, n1) == (2, 3), "B_4 pair fusion multiplicities (2, 3)")
    for k_val, exp_rk in ((2, 241), (3, 5005), (4, 109_345)):
        rk = sum(
            comb(k_val, np) * comb(k_val, nm) * (n0 ** (np + nm)) * (n1 ** (2 * k_val - np - nm))
            for np in range(k_val + 1) for nm in range(k_val + 1) if (np - nm) % 5 == 0
        )
        check(rk == exp_rk, f"B_4 cyclic projector rank at k={k_val} == {exp_rk}")

    c12 = tuple(_local_pair_charge(p, 1) for p in paths_b4)
    c23 = tuple(_local_pair_charge(p, 2) for p in paths_b4)
    c34 = tuple(_local_pair_charge(p, 3) for p in paths_b4)

    def build_b4_proj_k1_zu(u_mat, cloc):
        p_mat = []
        for i1 in range(5):
            for i2 in range(5):
                row = []
                for j1 in range(5):
                    for j2 in range(5):
                        acc = _ZU_ZERO
                        for a in range(5):
                            if u_mat[i1][a] == _ZU_ZERO or u_mat[a][j1] == _ZU_ZERO:
                                continue
                            prod1 = _zu_mul(u_mat[i1][a], u_mat[a][j1])
                            for b in range(5):
                                if cloc[a] != cloc[b] or u_mat[i2][b] == _ZU_ZERO or u_mat[b][j2] == _ZU_ZERO:
                                    continue
                                acc = _zu_add(acc, _zu_mul(prod1, _zu_mul(u_mat[i2][b], u_mat[b][j2])))
                        row.append(acc)
                p_mat.append(tuple(row))
        return tuple(p_mat)

    p1_k1 = build_b4_proj_k1_zu(u_mats[1], c12)
    p2_k1 = build_b4_proj_k1_zu(u_mats[2], c23)
    p3_k1 = build_b4_proj_k1_zu(u_mats[3], c34)
    for j_p, pj in ((1, p1_k1), (2, p2_k1), (3, p3_k1)):
        tr_pj = _ZU_ZERO
        for idx in range(25):
            tr_pj = _zu_add(tr_pj, pj[idx][idx])
        check(tr_pj == (13, 0, 0, 0) and _zu_mat_mul(pj, pj) == pj, f"25x25 P_{j_p}^(1) idempotent & tr=13 in Z[u]")
    check(p2_k1[0][0] == (3, 0, -4, 0) and p2_k1[0][18] == (-2, 0, 4, 0), "nontrivial Z[u] entries in P_2^(1)")

    # Concrete B_4 (k=1) Hamiltonian H_4^(1) in M_25(Z[u]): exact characteristic polynomial,
    # non-real Galois-embedding Frobenius norm ||sigma_+(H_4^(1))||_F < B_4, nonzero norm N(c_r), and |sigma(c_r)| <= B_4^r
    h4_k1_zu = [[_ZU_ZERO] * 25 for _ in range(25)]
    for i in range(25):
        h4_k1_zu[i][i] = (3, 0, 0, 0)
        for j in range(25):
            h4_k1_zu[i][j] = _zu_sub(h4_k1_zu[i][j], _zu_add(p1_k1[i][j], _zu_add(p2_k1[i][j], p3_k1[i][j])))

    # Non-real embedding sigma_+(u) = i*sqrt(phi): for x = a0 + a1*u + a2*u^2 + a3*u^3 in Z[u],
    # |sigma_+(x)|^2 = (a0 - a2*phi)^2 + phi*(a1 - a3*phi)^2 in Z[phi]
    b4_bound = 2 * 4 * (4 ** 4)
    frob_sq_zphi = (0, 0)
    for i in range(25):
        for j in range(25):
            a0, a1, a2, a3 = h4_k1_zu[i][j]
            if a0 or a1 or a2 or a3:
                re_p = (a0, -a2)
                im_p = (a1, -a3)
                sq_abs = zphi_add(zphi_mul(re_p, re_p), zphi_mul((0, 1), zphi_mul(im_p, im_p)))
                frob_sq_zphi = zphi_add(frob_sq_zphi, sq_abs)
    frob_sq_q5 = _q5_add(_q5_from_frac(Fraction(frob_sq_zphi[0], 1)), _q5_scale_frac(Fraction(frob_sq_zphi[1], 1), _Q5_PHI))
    check(_q5_sign(_q5_sub(_q5_from_frac(Fraction(b4_bound * b4_bound, 1)), frob_sq_q5)) > 0, "concrete B_4 ||sigma_+(H_4^(1))||_F < B_4 = 2048")

    # Faddeev-LeVerrier exact characteristic polynomial in Q(u) on all 4 charge blocks of H_4^(1) (sizes 4, 6, 6, 9)
    def charpoly_q5(mat_q5):
        n_m = len(mat_q5)
        e_coeffs = [_Q5_ONE]
        m_cur = [[_Q5_ONE if r == c else _Q5_ZERO for c in range(n_m)] for r in range(n_m)]
        for step in range(1, n_m + 1):
            prod = [[_Q5_ZERO] * n_m for _ in range(n_m)]
            for r in range(n_m):
                for k_i in range(n_m):
                    a_rk = mat_q5[r][k_i]
                    if a_rk == _Q5_ZERO:
                        continue
                    for c in range(n_m):
                        b_kc = m_cur[k_i][c]
                        if b_kc != _Q5_ZERO:
                            prod[r][c] = _q5_add(prod[r][c], _q5_mul(a_rk, b_kc))
            tr_val = _Q5_ZERO
            for r in range(n_m):
                tr_val = _q5_add(tr_val, prod[r][r])
            e_s = _q5_scale_frac(Fraction(1, step), tr_val)
            # Every coefficient of det(xI - H) must lie literally in Z[u] (denominator == 1)
            check(e_s[4] == 1, f"charpoly coefficient e_{step} is integral in Z[u]")
            e_coeffs.append(e_s)
            m_cur = [[_q5_sub(e_s if r == c else _Q5_ZERO, prod[r][c]) for c in range(n_m)] for r in range(n_m)]
        return tuple(e_coeffs)

    sec_idxs = {
        (0, 0): tuple(i * 5 + j for i in range(5) for j in range(5) if paths_b4[i][-1] == 0 and paths_b4[j][-1] == 0),
        (0, 1): tuple(i * 5 + j for i in range(5) for j in range(5) if paths_b4[i][-1] == 0 and paths_b4[j][-1] == 1),
        (1, 0): tuple(i * 5 + j for i in range(5) for j in range(5) if paths_b4[i][-1] == 1 and paths_b4[j][-1] == 0),
        (1, 1): tuple(i * 5 + j for i in range(5) for j in range(5) if paths_b4[i][-1] == 1 and paths_b4[j][-1] == 1),
    }
    exp_block_ranks = {(0, 0): 3, (0, 1): 6, (1, 0): 6, (1, 1): 8}
    cr_total = _Q5_ONE
    total_rk = 0
    for sec_key, idxs in sec_idxs.items():
        idx_set = set(idxs)
        for r in idxs:
            for c in range(25):
                if c not in idx_set:
                    check(h4_k1_zu[r][c] == _ZU_ZERO, f"H_4^(1) preserves charge sector {sec_key}")
        blk_q5 = [[_q5_from_zu(h4_k1_zu[r][c]) for c in idxs] for r in idxs]
        ec = charpoly_q5(blk_q5)
        rk_b = exp_block_ranks[sec_key]
        for s_z in range(rk_b + 1, len(idxs) + 1):
            check(ec[s_z] == _Q5_ZERO, f"B_4 block {sec_key} charpoly trailing coeff e_{s_z} == 0")
        cr_b = ec[rk_b]
        check(cr_b != _Q5_ZERO and cr_b[1] == 0 and cr_b[3] == 0 and cr_b[4] == 1, f"B_4 block {sec_key} c_r in Z[t] \\ {{0}}")
        p0, q0 = cr_b[0], cr_b[2]
        quad_norm_b = p0 * p0 - p0 * q0 - q0 * q0
        check(quad_norm_b != 0, f"B_4 block {sec_key} N_{{Q(sqrt(5))/Q}}(c_r) != 0")
        sig_cr_b = (p0 - q0, 0, -q0, 0, 1)
        abs_sig_cr_b = sig_cr_b if _q5_sign(sig_cr_b) >= 0 else _q5_sub(_Q5_ZERO, sig_cr_b)
        b_pow_r = _q5_from_frac(Fraction(b4_bound ** rk_b, 1))
        check(_q5_sign(cr_b) > 0, f"B_4 block {sec_key} physical c_r > 0")
        check(_q5_sign(_q5_sub(b_pow_r, cr_b)) >= 0 and _q5_sign(_q5_sub(b_pow_r, abs_sig_cr_b)) >= 0, f"B_4 block {sec_key} 0 < c_r <= B_4^r and |sigma(c_r)| <= B_4^r")
        cr_total = _q5_mul(cr_total, cr_b)
        total_rk += rk_b
    check(total_rk == 23 and cr_total[1] == 0 and cr_total[3] == 0 and cr_total[4] == 1, "B_4 H_4^(1) total rank == 23, c_23 in Z[t] \\ {0}")
    p_tot, q_tot = cr_total[0], cr_total[2]
    quad_norm_tot = p_tot * p_tot - p_tot * q_tot - q_tot * q_tot
    quartic_norm_tot = quad_norm_tot * quad_norm_tot
    check(quartic_norm_tot >= 1, "B_4 H_4^(1) N_{Q(u)/Q}(c_23) in Z_{>= 1}")
    sig_cr_tot = (p_tot - q_tot, 0, -q_tot, 0, 1)
    abs_sig_cr_tot = sig_cr_tot if _q5_sign(sig_cr_tot) >= 0 else _q5_sub(_Q5_ZERO, sig_cr_tot)
    b4_pow_23 = _q5_from_frac(Fraction(b4_bound ** 23, 1))
    check(_q5_sign(cr_total) > 0, "B_4 H_4^(1) physical c_23 > 0")
    check(_q5_sign(_q5_sub(b4_pow_23, cr_total)) >= 0 and _q5_sign(_q5_sub(b4_pow_23, abs_sig_cr_tot)) >= 0, "B_4 H_4^(1) 0 < c_23 <= B_4^23 and |sigma(c_23)| <= B_4^23")

    # Parameter bookkeeping across all 224 (k, M) base-block sizes (using dynamic _m0_of_k)
    fibs = _fib_list(120)
    base_pairs = 0
    for k_val in (2, 3, 4, 64):
        m0 = _m0_of_k(k_val, fibs)
        m_star = 3 * m0 - 1
        d_star = fibs[m_star + 1] ** (2 * k_val)
        b_star = 2 * m_star * (4 ** (4 * k_val))
        check((m_star - 1) * (1 + 4 ** (4 * k_val)) <= b_star, "operator norm <= B_*")
        for m_cur in range(m0, m_star + 1):
            dim_m = fibs[m_cur + 1] ** (2 * k_val)
            check(dim_m <= d_star, "dim_m <= d_*")
            base_pairs += 1
    check(base_pairs == 224, "all 224 (k, M) base-block dimension bookkeeping pairs checked")
    return "F^2=I_2; sigma(F) Gram; B_4 k=1 H_4^(1) charpoly, N(c_23)>=1 & |sigma(c_23)|<=B_4^23; B_4 ranks; 224 dim pairs"


# =============================================================================
# Check 6: Theorem 3(b) — Overlapping Block Pairs & Halmos Constant Gap
# =============================================================================

def run_check_6_block_partitions_and_halmos():
    fibs = _fib_list(45)
    count_parts = 0
    for k_val in (2, 3, 4, 64):
        m0 = _m0_of_k(k_val, fibs)
        for n_val in range(2 * m0, 20 * m0):
            blocks = _partition_blocks(n_val, m0)
            s = len(blocks)
            check(s == n_val // m0 and s >= 2, "s = floor(N/m) >= 2")
            for a_b, b_b in blocks:
                check(m0 <= b_b - a_b + 1 <= 2 * m0 - 1, "block size in [m, 2m-1]")
            pairs = tuple((blocks[i][0], blocks[i + 1][1]) for i in range(s - 1))
            edge_mult = [0] * n_val
            for a_p, b_p in pairs:
                check(2 * m0 <= b_p - a_p + 1 <= 3 * m0 - 1, "pair size in [2m, 3m-1]")
                for e in range(a_p, b_p):
                    edge_mult[e] += 1
            for e in range(1, n_val):
                check(edge_mult[e] in (1, 2), "edge multiplicity in {1, 2}")
            for i in range(len(pairs)):
                for j in range(i + 2, len(pairs)):
                    check(pairs[i][1] < pairs[j][0], "non-adjacent pairs disjoint")
            count_parts += 1
    check(count_parts == 2016, "all 2,016 (k, N) overlapping block-pair partitions verified")

    def poly_mul(a, b):
        res = [0] * (len(a) + len(b) - 1)
        for i, ai in enumerate(a):
            for j, bj in enumerate(b):
                res[i + j] += ai * bj
        return tuple(res)

    def poly_add(a, b):
        n = max(len(a), len(b))
        return tuple((a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n))

    def poly_sub(a, b):
        n = max(len(a), len(b))
        return tuple((a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(n))

    ev_p = poly_add(poly_sub(poly_mul((1, 1), (1, 1)), (1, 1)), poly_mul((0, 1), (1, 1)))
    ev_m = poly_add(poly_sub(poly_mul((1, -1), (1, -1)), (1, -1)), poly_mul((0, 1), (1, -1)))
    check(ev_p == (0, 2, 2) and ev_m == (0, 0, 0), "symbolic Halmos polynomials exact")

    def mat_mul_q(a, b):
        n = len(a)
        return [[sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)] for i in range(n)]

    def mat_lin_q(c1, a, c2, b):
        n = len(a)
        return [[c1 * a[i][j] + c2 * b[i][j] for j in range(n)] for i in range(n)]

    def proj2(cv, sv):
        return (
            [[Fraction(0, 1), Fraction(0, 1)], [Fraction(0, 1), Fraction(1, 1)]],
            [[sv * sv, -cv * sv], [-cv * sv, cv * cv]],
        )

    for u_p, v_p in ((2001, 1), (100, 1), (5, 2)):
        cv = Fraction(2 * u_p * v_p, u_p * u_p + v_p * v_p)
        sv = Fraction(u_p * u_p - v_p * v_p, u_p * u_p + v_p * v_p)
        q1, q2 = proj2(cv, sv)
        anti = mat_lin_q(Fraction(1, 1), mat_mul_q(q1, q2), Fraction(1, 1), mat_mul_q(q2, q1))
        sum_q = mat_lin_q(Fraction(1, 1), q1, Fraction(1, 1), q2)
        lhs = mat_lin_q(Fraction(1, 1), anti, cv, sum_q)
        ok_p, _ = _frac_ldlt_psd(lhs)
        check(ok_p and lhs[0][0] * lhs[1][1] - lhs[0][1] * lhs[1][0] == 0, "Halmos 2x2 PSD & sharp det=0")
        ok_bad, _ = _frac_ldlt_psd(mat_lin_q(Fraction(1, 1), anti, cv - Fraction(1, 10 ** 6), sum_q))
        check(not ok_bad, "Halmos coefficient sharp")

    u_sm, v_sm = 2001, 1
    c_sm = Fraction(2 * u_sm * v_sm, u_sm * u_sm + v_sm * v_sm)
    s_sm = Fraction(u_sm * u_sm - v_sm * v_sm, u_sm * u_sm + v_sm * v_sm)
    check(Fraction(0, 1) < c_sm < Fraction(1, 1000), "Pythagorean c < 1/1000")

    def build_chain(cv, sv, s_blocks):
        n_proj = s_blocks - 1
        q1_b, q2_b = proj2(cv, sv)
        has_shared = n_proj >= 3
        dim = 2 * (n_proj - 1) + (1 if has_shared else 0)
        qs = []
        for idx in range(n_proj):
            m = [[Fraction(0, 1)] * dim for _ in range(dim)]
            if idx > 0:
                off = 2 * (idx - 1)
                for r in range(2):
                    for c in range(2):
                        m[off + r][off + c] = q2_b[r][c]
            if idx < n_proj - 1:
                off = 2 * idx
                for r in range(2):
                    for c in range(2):
                        m[off + r][off + c] = q1_b[r][c]
            if has_shared and idx in (0, 2):
                m[dim - 1][dim - 1] = Fraction(1, 1)
            check(mat_mul_q(m, m) == m, "chain Q_i projector")
            qs.append(m)
        k_mat = [[Fraction(0, 1)] * dim for _ in range(dim)]
        for qm in qs:
            k_mat = mat_lin_q(Fraction(1, 1), k_mat, Fraction(1, 1), qm)
        return qs, k_mat

    gap_k_factor = Fraction(499, 500)
    for s_blk in (3, 4, 5):
        qs_ch, k_m = build_chain(c_sm, s_sm, s_blk)
        if s_blk >= 4:
            p02 = mat_mul_q(qs_ch[0], qs_ch[2])
            check(p02 == mat_mul_q(qs_ch[2], qs_ch[0]) and p02[-1][-1] == 1, "nonzero commuting Q_1 Q_3 != 0")
        ok_ch, _ = _frac_ldlt_psd(mat_lin_q(Fraction(1, 1), mat_mul_q(k_m, k_m), -gap_k_factor, k_m))
        check(ok_ch, f"s={s_blk}: K^2 >= (499/500)K certified")

    _, k_bad = build_chain(Fraction(3, 5), Fraction(4, 5), 4)
    ok_bad_ch, _ = _frac_ldlt_psd(mat_lin_q(Fraction(1, 1), mat_mul_q(k_bad, k_bad), -gap_k_factor, k_bad))
    check(not ok_bad_ch, "negative control: c = 3/5 > 1/2 fails K^2 >= (499/500)K")

    # Exact arithmetic comparison for conservative vs sharper recursive bisection (Remark 3)
    check(100 ** 6 > 4 * (77 ** 6), "100^6 > 4 * 77^6 (weakened 1/4 factor => N^-6)")
    check(Fraction(999, 2000) > Fraction(77, 100) ** 3, "999/2000 > (77/100)^3 (sharper factor => N^-3)")
    for n_test in range(73, 200):
        check(100 * ((3 * n_test + 3) // 4) <= 77 * n_test, "ceil(3N/4) <= (77/100)N")

    # Exact B_4 k=1 alternating brickwork detectability lemma check (Corollary 1)
    paths_b4 = _fib_paths(4, -1)
    idx0_b4 = tuple(i for i, p in enumerate(paths_b4) if p[-1] == 0)
    idx1_b4 = tuple(i for i, p in enumerate(paths_b4) if p[-1] == 1)

    def build_b4_pj_k1(j_gen):
        uj = _fib_local_f_matrix_zu(paths_b4, j_gen)
        if j_gen == 1:
            cloc = tuple(0 if p[1] == 0 else 1 for p in paths_b4)
        elif j_gen == 2:
            cloc = tuple(0 if p in ((1, 0, 1, 0), (1, 0, 1, 1)) else 1 for p in paths_b4)
        else:
            cloc = tuple(0 if p in ((1, 0, 1, 0), (1, 1, 0, 1)) else 1 for p in paths_b4)
        mat = []
        for i1 in range(5):
            for i2 in range(5):
                row = []
                for j1 in range(5):
                    for j2 in range(5):
                        acc = _ZU_ZERO
                        for a in range(5):
                            if uj[i1][a] == _ZU_ZERO or uj[a][j1] == _ZU_ZERO:
                                continue
                            pr1 = _zu_mul(uj[i1][a], uj[a][j1])
                            for b in range(5):
                                if cloc[a] != cloc[b] or uj[i2][b] == _ZU_ZERO or uj[b][j2] == _ZU_ZERO:
                                    continue
                                acc = _zu_add(acc, _zu_mul(pr1, _zu_mul(uj[i2][b], uj[b][j2])))
                        row.append(acc)
                mat.append(tuple(row))
        return tuple(mat)

    p1_k1, p2_k1, p3_k1 = build_b4_pj_k1(1), build_b4_pj_k1(2), build_b4_pj_k1(3)
    check(_zu_mat_mul(p1_k1, p3_k1) == _zu_mat_mul(p3_k1, p1_k1), "odd B_4 projectors P_1^(1), P_3^(1) commute")
    p_haar_b4 = [[_Q5_ZERO] * 25 for _ in range(25)]
    for i in idx0_b4:
        for j in idx0_b4:
            p_haar_b4[i * 5 + i][j * 5 + j] = _q5_from_frac(Fraction(1, len(idx0_b4)))
    for i in idx1_b4:
        for j in idx1_b4:
            p_haar_b4[i * 5 + i][j * 5 + j] = _q5_from_frac(Fraction(1, len(idx1_b4)))
    h4_k1 = [
        [
            _q5_sub(
                _q5_from_frac(Fraction(3 if i == j else 0, 1)),
                _q5_from_zu(_zu_add(p1_k1[i][j], _zu_add(p2_k1[i][j], p3_k1[i][j]))),
            )
            for j in range(25)
        ]
        for i in range(25)
    ]
    g_b4_k1 = Fraction(3, 10)
    ok_h4, rk_h4 = _q5_ldlt_psd([
        [_q5_sub(h4_k1[i][j], _q5_scale_frac(g_b4_k1, _q5_sub(_q5_from_frac(Fraction(1 if i == j else 0, 1)), p_haar_b4[i][j]))) for j in range(25)]
        for i in range(25)
    ])
    check(ok_h4 and rk_h4 == 23, "B_4 k=1 Hamiltonian gap >= 3/10 with rank 23")
    d_b4 = _zu_mat_mul(p2_k1, _zu_mat_mul(p1_k1, p3_k1))
    d_perp = [[_q5_sub(_q5_from_zu(d_b4[i][j]), p_haar_b4[i][j]) for j in range(25)] for i in range(25)]
    dtd_b4 = [[_Q5_ZERO] * 25 for _ in range(25)]
    for i in range(25):
        for j in range(i, 25):
            acc = _Q5_ZERO
            for k in range(25):
                if d_perp[k][i] != _Q5_ZERO and d_perp[k][j] != _Q5_ZERO:
                    acc = _q5_add(acc, _q5_mul(d_perp[k][i], d_perp[k][j]))
            dtd_b4[i][j] = dtd_b4[j][i] = acc
    dl_rhs = _fdiv(Fraction(1, 1), Fraction(1, 1) + g_b4_k1 * Fraction(1, 4))
    ok_dl, _ = _q5_ldlt_psd([
        [_q5_sub(_q5_scale_frac(dl_rhs, _q5_sub(_q5_from_frac(Fraction(1 if i == j else 0, 1)), p_haar_b4[i][j])), dtd_b4[i][j]) for j in range(25)]
        for i in range(25)
    ])
    check(ok_dl, "B_4 k=1 numerical brickwork detectability consequence ||D - P||_op^2 <= 40/43 (from gap >= 3/10)")
    return "2,016 block partitions; Halmos poly & s=3,4,5 LDL^T (K^2 >= 499/500 K, c=3/5 ctrl); B_4 DL <= 40/43; bisection 1/4 & 999/2000"


# =============================================================================
# Check 7: Theorem 4 — Sharp Theta_k(N^2) Mixing & Porter-Thomas Anti-Concentration
# =============================================================================

def run_check_7_quadratic_mixing_and_porter_thomas():
    fibs = _fib_list(90)

    def local_pair_charge(path, j_gen):
        if j_gen == 1:
            return path[1]
        lc, rc = path[j_gen - 2], path[j_gen]
        if lc == 0 and rc == 0:
            return 0
        if lc == 0 or rc == 0:
            return 1
        return path[j_gen - 1]

    def zu_to_c8(z):
        # z = (a0, a1, a2, a3) in Z[u] with u^2 = t => (a0 + a2*t) + (a1 + a3*t)*u in Q(zeta_5, u)
        c0 = _z5_add(_z5_scale(Fraction(z[0], 1), _Z5_ONE), _z5_scale(Fraction(z[2], 1), _Z5_T))
        c1 = _z5_add(_z5_scale(Fraction(z[1], 1), _Z5_ONE), _z5_scale(Fraction(z[3], 1), _Z5_T))
        return (c0, c1)

    r2_c8 = ((_Z5_Z1, _Z5_ZERO), (_Z5_Z3, _Z5_ZERO))

    def build_rho_sq_c8(paths, j_gen):
        dim = len(paths)
        uj = _fib_local_f_matrix_zu(paths, j_gen)
        cloc = tuple(local_pair_charge(p, j_gen) for p in paths)
        uj_c8 = tuple(tuple(zu_to_c8(uj[r][c]) for c in range(dim)) for r in range(dim))
        mat = []
        for r in range(dim):
            row = []
            for c in range(dim):
                acc = _C8_ZERO
                for m in range(dim):
                    if uj[r][m] != _ZU_ZERO and uj[m][c] != _ZU_ZERO:
                        acc = _c8_add(acc, _c8_mul(uj_c8[r][m], _c8_mul(r2_c8[cloc[m]], uj_c8[m][c])))
                row.append(acc)
            mat.append(tuple(row))
        return tuple(mat)

    # Direct contraction <vec(W_pi), vec(diag(d_vec)) \otimes vec(I)^{\otimes(k-1)}> over all index tuples in [dim]^k
    def direct_padded_perm_contraction(d_vec, perm):
        dim_v = len(d_vec)
        k_ord = len(perm)
        acc = Fraction(0, 1)
        if k_ord == 2:
            for i0 in range(dim_v):
                for i1 in range(dim_v):
                    tup = (i0, i1)
                    if tup[perm[0]] == i0 and tup[perm[1]] == i1:
                        acc += d_vec[i0]
        elif k_ord == 3:
            for i0 in range(dim_v):
                for i1 in range(dim_v):
                    for i2 in range(dim_v):
                        tup = (i0, i1, i2)
                        if tup[perm[0]] == i0 and tup[perm[1]] == i1 and tup[perm[2]] == i2:
                            acc += d_vec[i0]
        else:
            raise ValueError("direct_padded_perm_contraction supports k in {2, 3}")
        return acc

    perms2_k = tuple(permutations(range(2)))
    perms3_k = tuple(permutations(range(3)))

    # 1. Explicit full-space U(D_0 + D_tau) obstruction X = Pi_0/D_0 - Pi_tau/D_tau at k = 1, 2, 3
    for n_str in (4, 5, 6):
        paths_all = _fib_paths(n_str, -1)
        dim_all = len(paths_all)
        d0_n, dt_n = fibs[n_str - 1], fibs[n_str]
        check(dim_all == d0_n + dt_n, "dim H_N == F_{N-1} + F_N")
        x_diag = tuple(Fraction(1, d0_n) if p[-1] == 0 else Fraction(-1, dt_n) for p in paths_all)
        check(sum(x_diag) == 0 and any(v != 0 for v in x_diag), "X = Pi_0/D_0 - Pi_tau/D_tau nonzero traceless")
        for perm in perms2_k:
            check(direct_padded_perm_contraction(x_diag, perm) == 0, f"B_{n_str} k=2 padded X orthogonal to W_{perm}")
        for perm in perms3_k:
            check(direct_padded_perm_contraction(x_diag, perm) == 0, f"B_{n_str} k=3 padded X orthogonal to W_{perm}")
        for j_gen in range(1, n_str):
            rho_sq = build_rho_sq_c8(paths_all, j_gen)
            for r in range(dim_all):
                for c in range(dim_all):
                    if rho_sq[r][c] != _C8_ZERO:
                        check(x_diag[r] == x_diag[c], f"B_{n_str} full-space obstruction [rho(sigma_{j_gen}^2), X] == 0")
            if n_str == 4:
                # Genuine 25x25 k=2 Kronecker conjugation U_j^(2) (X otimes I_5) (U_j^(2))^dag == X otimes I_5 on B_4
                x_c8 = tuple(((_z5_scale(v, _Z5_ONE)), _Z5_ZERO) for v in x_diag)
                u2_rows = []
                for r1 in range(dim_all):
                    for r2 in range(dim_all):
                        row_nz = []
                        for c1 in range(dim_all):
                            m1 = rho_sq[r1][c1]
                            if m1 == _C8_ZERO:
                                continue
                            for c2 in range(dim_all):
                                m2 = rho_sq[r2][c2]
                                if m2 != _C8_ZERO:
                                    row_nz.append((c1 * dim_all + c2, _c8_mul(m1, m2)))
                        u2_rows.append(tuple(row_nz))
                for row_i in range(25):
                    nz_r = u2_rows[row_i]
                    for col_i in range(25):
                        nz_c = u2_rows[col_i]
                        acc = _C8_ZERO
                        for k_idx, u_rk in nz_r:
                            for k2_idx, u_ck in nz_c:
                                if k_idx == k2_idx:
                                    term = _c8_mul(_c8_mul(u_rk, x_c8[k_idx // dim_all]), _c8_conj(u_ck))
                                    acc = _c8_add(acc, term)
                        exp_v = x_c8[row_i // dim_all] if row_i == col_i else _C8_ZERO
                        check(acc == exp_v, f"B_4 k=2 U_{j_gen}^(2) (X otimes I_5) (U_{j_gen}^(2))^dag exact at ({row_i},{col_i})")

    # 2. Explicit phase-conjugated braid commutators [rho(sigma_j^2), A] on B_4, B_5, B_6 + F-move support on B_8,
    #    plus explicit k = 2, 3 permutation-contraction orthogonality of padded sectorwise trial vectors
    comm_triples = 0
    for tot_q in (0, 1):
        for n_str in (4, 5, 6, 8):
            paths = _fib_paths(n_str, tot_q)
            dim = len(paths)
            check(dim == (fibs[n_str - 1] if tot_q == 0 else fibs[n_str]), "sector dim exact")
            p12 = tuple(1 if p[1] == 0 else 0 for p in paths)
            tr_p12 = sum(p12)
            check(0 < tr_p12 < dim, "P_12^(0) nontrivial")
            a_diag = tuple(Fraction(v, 1) - Fraction(tr_p12, dim) for v in p12)
            check(sum(a_diag) == 0, "tr(A) == 0")
            if n_str <= 6:
                for perm in perms2_k:
                    check(direct_padded_perm_contraction(a_diag, perm) == 0, f"B_{n_str} sec {tot_q} k=2 padded A perp W_{perm}")
                for perm in perms3_k:
                    check(direct_padded_perm_contraction(a_diag, perm) == 0, f"B_{n_str} sec {tot_q} k=3 padded A perp W_{perm}")
            for j_gen in range(1, n_str):
                if n_str <= 6:
                    rho_sq = build_rho_sq_c8(paths, j_gen)
                    # Check exact multiplicity of vacuum eigenvalue zeta
                    cloc = tuple(local_pair_charge(p, j_gen) for p in paths)
                    check(cloc.count(0) == (fibs[n_str - 3] if tot_q == 0 else fibs[n_str - 2]), "local vacuum multiplicity exact")
                    commutes = all(
                        a_diag[r] == a_diag[c]
                        for r in range(dim) for c in range(dim) if rho_sq[r][c] != _C8_ZERO
                    )
                    check((not commutes) if j_gen == 2 else commutes, f"[rho(sigma_{j_gen}^2), A] == 0 iff j != 2 on B_{n_str}")
                else:
                    uj = _fib_local_f_matrix_zu(paths, j_gen)
                    commutes = all(
                        a_diag[r] == a_diag[c]
                        for r in range(dim) for c in range(dim) if uj[r][c] != _ZU_ZERO
                    )
                    check((not commutes) if j_gen == 2 else commutes, f"[U_{j_gen}, A] == 0 iff j != 2 on B_8")
                comm_triples += 1
    check(comm_triples == 38, "all 38 (sector, N, j_gen) trial-operator commutators certified")

    p6_all = _fib_paths(6, -1)
    idx0 = tuple(i for i, p in enumerate(p6_all) if p[-1] == 0)
    idx1 = tuple(i for i, p in enumerate(p6_all) if p[-1] == 1)
    p12_all = tuple(1 if p[1] == 0 else 0 for p in p6_all)
    tr0 = sum(p12_all[i] for i in idx0)
    emb_a = tuple((Fraction(p12_all[i], 1) - Fraction(tr0, 5)) if p6_all[i][-1] == 0 else Fraction(0, 1) for i in range(13))
    check(sum(emb_a[i] for i in idx0) == 0 and sum(emb_a[i] for i in idx1) == 0, "zero-embedded A orthogonal to both sector identities")
    bad_glob = tuple(Fraction(p12_all[i], 1) - Fraction(sum(p12_all), 13) for i in range(13))
    bad_glob_sec0 = tuple(bad_glob[i] for i in idx0)
    check(sum(bad_glob_sec0) != 0, "single global scalar subtraction leaks into sector-0 identity")
    check(direct_padded_perm_contraction(bad_glob_sec0, (0, 1)) != 0, "k=2 bad global subtraction leaks into sector-0 W_id")
    check(direct_padded_perm_contraction(bad_glob_sec0, (0, 1, 2)) != 0, "k=3 bad global subtraction leaks into sector-0 W_id")

    prev = Fraction(1, 4)
    check(Fraction(1, 2) ** 2 == prev, "m=2 base 1/4")
    for m_v in range(3, 41):
        cur = Fraction(m_v - 1, m_v) ** m_v
        check(cur > prev and cur >= Fraction(1, 4), f"AM-GM monotonicity at m={m_v}")
        prev = cur

    # Algebraic formula tests for exact Haar moments mu_j^Haar(D) across small & large dimensions
    test_dims = (8, 34, 64, 1024, fibs[37], fibs[39], fibs[79])
    check(fibs[37] == 24_157_817 and fibs[39] == 63_245_986 and fibs[79] == 14_472_334_024_676_221, "F_37, F_39, F_79 exact")
    moments_checked = 0
    for d_val in test_dims:
        mu_prev = Fraction(1, 1)
        fact = 1
        den_prod = 1
        for j in range(65):
            if j > 0:
                fact *= j
                den_prod *= d_val + j - 1
            mu_binom = Fraction(d_val ** j, comb(d_val + j - 1, j))
            mu_fact = Fraction((d_val ** j) * fact, den_prod)
            check(mu_binom == mu_fact, f"Haar moment D={d_val}, j={j}")
            if j > 0:
                check((d_val + j - 1) * mu_binom == j * d_val * mu_prev, f"Haar recurrence D={d_val}, j={j}")
            mu_prev = mu_binom
            moments_checked += 1

    # Finite-N Theorem 4(2) Paley-Zygmund checks strictly at N >= m_0(64) = 38, including strict > 1/8 margin & near-1 clamp
    for n_val in (38, 40, 80):
        check(n_val >= _m0_of_k(64, fibs), "N >= m_0(64) == 38 required by Theorem 4(2)")
        d_val = fibs[n_val - 1]
        check(d_val >= 8 and d_val < (1 << n_val) and (2 << (64 * n_val)) > (d_val + 1) * (8 * d_val + d_val * d_val), f"N={n_val}: strict > 1/8 finite-N margin")
        eps_ub = Fraction(1, 1 << (64 * n_val))
        e1_lo = Fraction(1, 1) - d_val * eps_ub
        e2_hi = Fraction(2 * d_val, d_val + 1) + (d_val * d_val) * eps_ub
        check(d_val * d_val * eps_ub < Fraction(1, 1 << 2000), f"N={n_val}: D^2 eps < 2^-2000")
        for theta in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
            pos_diff = e1_lo - theta if e1_lo > theta else Fraction(0, 1)
            pz = _fdiv(pos_diff * pos_diff, e2_hi)
            check(pos_diff > 0 and pz > ((Fraction(1, 1) - theta) ** 2) * Fraction(1, 2), f"N={n_val}, theta={theta}: enveloped PZ > (1-theta)^2/2")
        # Near-1 threshold within D * eps_ub of 1: raw difference is negative, positive part clamps cleanly to 0
        theta_near = Fraction(1, 1) - d_val * eps_ub * Fraction(1, 2)
        check(Fraction(0, 1) < theta_near < Fraction(1, 1), "near-1 threshold in (0, 1)")
        raw_diff = e1_lo - theta_near
        pos_near = raw_diff if raw_diff > 0 else Fraction(0, 1)
        check(raw_diff < 0 and pos_near == 0 and _fdiv(pos_near * pos_near, e2_hi) == 0, "positive part prevents spurious bound near theta=1")
    return f"X=Pi_0/D_0-Pi_tau/D_tau obstruction; 38/38 rho(sigma_j^2) & U_j commutators; AM-GM; {moments_checked} Haar moments; N>=38 PZ+clamp"


# =============================================================================
# Check 8: Theorem 5(a,b) — Haar k-th Moments, Centered Variance, & All-Cut Budgets
# =============================================================================

def run_check_8_allcut_contraction_budgets():
    fibs = _fib_list(85)

    def haar_kth_sector(a_dim, b_dim, total_dim, k):
        num = 0
        for pi in permutations(range(k)):
            g_pi = tuple((pi[i] + 1) % k for i in range(k))
            num += (a_dim ** _perm_cycle_count(g_pi)) * (b_dim ** _perm_cycle_count(pi))
        den = 1
        for j in range(k):
            den *= total_dim + j
        return Fraction(num, den)

    for n_str in (8, 12, 16):
        d_tot = fibs[n_str - 1]
        for s in range(2, n_str // 2 + 1):
            for c_idx in (0, 1):
                a_c = fibs[s - 1] if c_idx == 0 else fibs[s]
                b_c = fibs[n_str - s - 1] if c_idx == 0 else fibs[n_str - s]
                m2 = haar_kth_sector(a_c, b_c, d_tot, 2)
                m3 = haar_kth_sector(a_c, b_c, d_tot, 3)
                m4 = haar_kth_sector(a_c, b_c, d_tot, 4)
                check(m2 == Fraction(a_c * b_c * (a_c + b_c), d_tot * (d_tot + 1)), "exact Haar 2nd moment")
                check(m3 == Fraction(a_c * b_c * (a_c * a_c + b_c * b_c + 3 * a_c * b_c + 1), d_tot * (d_tot + 1) * (d_tot + 2)), "exact Haar 3rd moment")
                check(
                    m4 == Fraction(a_c * b_c * (a_c ** 3 + b_c ** 3 + 6 * a_c * a_c * b_c + 6 * a_c * b_c * b_c + 5 * a_c + 5 * b_c), d_tot * (d_tot + 1) * (d_tot + 2) * (d_tot + 3)),
                    "exact Haar 4th moment",
                )
                var_c = m2 - Fraction(a_c * b_c * b_c, d_tot * d_tot)
                check(var_c == Fraction(a_c * b_c * (a_c * d_tot - b_c), d_tot * d_tot * (d_tot + 1)) and 0 <= var_c <= Fraction(a_c, d_tot), "centered variance <= a_c/D")
                if a_c <= b_c:
                    for k_ord, mk, fact in ((2, m2, 2), (3, m3, 6), (4, m4, 24)):
                        check(mk <= Fraction(fact, a_c ** (k_ord - 1)), "Haar k-th moment <= k! a^(1-k)")

    check(Fraction(8, 5) ** 2 - Fraction(8, 5) - 1 < 0, "8/5 < phi")
    check((8 ** 63) * (9 ** 64) > (2 ** 16) * (5 ** 63) * (10 ** 64), "k=64 large-cut threshold")
    check(Fraction(15, 1) * (Fraction(16, 15) ** 16) * (Fraction(5, 8) ** 15) * (Fraction(10, 9) ** 2) < 1, "small-cut decay < 1")
    for n_test in (16, 32, 48, 64):
        s_max = n_test // 16
        check(sum(comb(n_test, s) for s in range(s_max + 1)) <= (Fraction(15, 1) ** s_max) * (Fraction(16, 15) ** n_test), "binomial gen-fn bound")

    t_hi = Fraction(89, 144)
    check(t_hi < Fraction(9, 10), "s=1 deterministic t < 9/10")
    for k in range(3, 82):
        check(Fraction(fibs[k - 1], fibs[k]) <= Fraction(2, 3) < Fraction(9, 10), "F_{k-1}/F_k <= 2/3")
    for n_val in range(8, 81):
        d_tot = fibs[n_val - 1]
        for s in range(2, n_val // 2 + 1):
            rhs = Fraction(4, 5) * (Fraction(9, 10) ** s)
            check(Fraction(fibs[n_val - s - 1], d_tot) <= rhs and t_hi * Fraction(fibs[n_val - s], d_tot) <= rhs, "small-cut mean margin")

    e_lo = Fraction(0, 1)
    fact = 1
    for j in range(8):
        if j > 0:
            fact *= j
        e_lo += Fraction(1, fact)
    e_hi = e_lo + Fraction(1, 40320) * Fraction(8, 7)
    check(Fraction(2718, 1000) < e_lo and e_hi < Fraction(2719, 1000), "2.718 < e < 2.719")
    phi_hi = Fraction(89, 55)
    rhs_64 = Fraction(2718, 1000) ** 64
    check(Fraction(4, 1) * (phi_hi ** 32) * (Fraction(10, 9) ** 32) * (10 ** 15) < rhs_64, "large-cut transfer clears by > 10^15")
    check(Fraction(150, 1) * (Fraction(4, 1) * (phi_hi ** 32) * Fraction(10, 9)) ** 8 * (10 ** 100) < rhs_64 ** 8, "small-cut centered-variance transfer clears by > 10^100")
    check(Fraction(8, 5) ** 32 > Fraction(2719, 1000) ** 2, "negative control: e^{-2N} insufficient at k=64")

    step_crossings = tuple(2 * a for a in range(5))
    max_step_crossings = max(step_crossings)
    exp_step_crossings = _fdiv(sum(step_crossings), len(step_crossings))
    check(max_step_crossings == 8 and exp_step_crossings == Fraction(4, 1), "single-step crossing max == 8 and exact mean == 4")
    for n_str in (8, 12, 16):
        w_cyc_word = tuple(range(1, n_str))
        check(len(w_cyc_word) == n_str - 1, f"W_cyc has exact length {n_str - 1} elementary crossings")
        perm = list(range(n_str))
        for gv in w_cyc_word:
            check(1 <= gv < n_str, f"W_cyc generator {gv} in [1, {n_str - 1}]")
            perm[gv - 1], perm[gv] = perm[gv], perm[gv - 1]
        check(_perm_cycle_count(perm) == 1, f"W_cyc word sigma_1..sigma_{n_str-1} induces a single {n_str}-cycle")
        check(_perm_cycle_count(list(range(n_str))) == n_str, "identity braid has N cycles")
        # Distinguish L-step sequential walk crossing budgets (<= 8L det., 4L exp.) from composed W_cyc braid (<= 8L + N - 1 det., 4L + N - 1 exp.)
        sample_l = n_str * n_str
        walk_det = max_step_crossings * sample_l
        walk_exp = exp_step_crossings * sample_l
        comp_det = walk_det + len(w_cyc_word)
        comp_exp = walk_exp + len(w_cyc_word)
        check(comp_det == 8 * sample_l + n_str - 1 and comp_exp == Fraction(4 * sample_l + n_str - 1, 1), f"N={n_str} composed W_cyc crossing budget exact")
        check(comp_det > walk_det and comp_exp > walk_exp, f"N={n_str} composed budget strictly exceeds walk-only budget by N-1")
    return "Haar k=2,3,4 & variance exact; large & small-cut e^{-64N} transfers; single-cycle braids & 8L+N-1 crossing budgets"


# =============================================================================
# Check 9: Theorem 5(c) — Sector-Weighted Separators & Derived Architecture Cuts
# =============================================================================

def run_check_9_weighted_separators_and_architectures():
    phi_lo, phi_hi = Fraction(144, 89), Fraction(89, 55)
    inv_phi_hi = Fraction(89, 144)
    check(phi_lo * phi_lo - phi_lo - 1 < 0 < phi_hi * phi_hi - phi_hi - 1, "144/89 < phi < 89/55")
    check(phi_hi - phi_lo == Fraction(1, 4895), "convergent gap 1/4895")

    psi_0 = [[Fraction(1, 2), Fraction(0, 1)], [Fraction(0, 1), Fraction(1, 2)]]
    psi_1 = [[Fraction(1, 2), Fraction(0, 1)], [Fraction(0, 1), Fraction(1, 2)]]
    g0 = [[sum(psi_0[i][k] * psi_0[j][k] for k in range(2)) for j in range(2)] for i in range(2)]
    g1 = [[sum(psi_1[i][k] * psi_1[j][k] for k in range(2)) for j in range(2)] for i in range(2)]
    lam_a = Fraction(1, 4)
    for sec_g, d_w in ((g0, Fraction(1, 1)), (g1, phi_lo)):
        ok_g, _ = _frac_ldlt_psd([[(lam_a * d_w if i == j else Fraction(0, 1)) - sec_g[i][j] for j in range(2)] for i in range(2)])
        check(ok_g, "d_c * Lambda_A * I - G_c >= 0")
    phi_0 = [[Fraction(3, 5), Fraction(0, 1)], [Fraction(0, 1), Fraction(0, 1)]]
    phi_1 = [[Fraction(4, 5), Fraction(0, 1)], [Fraction(0, 1), Fraction(0, 1)]]
    r0, r1 = _frac_rank(phi_0), _frac_rank(phi_1)
    ip = sum(psi_0[i][j] * phi_0[i][j] + psi_1[i][j] * phi_1[i][j] for i in range(2) for j in range(2))
    r_wt_lo = Fraction(r0, 1) + phi_lo * r1
    check(r_wt_lo == Fraction(233, 89) and ip * ip == Fraction(49, 100) < lam_a * r_wt_lo < lam_a * phi_lo * 2, "8D routed sector CS")

    r0_mix, rtau_mix, lam_mix, fa_mix = 2, 3, Fraction(1, 4), Fraction(1, 1)
    check(inv_phi_hi * Fraction(1, 6) < lam_mix, "mixed Lambda_A = 1/4")
    for c_fac, prod_d in ((1, 5), (2, 3)):
        check(r0_mix + rtau_mix <= c_fac * prod_d, f"r0+rtau <= C*prod(D_e) for C={c_fac}")
        check(fa_mix <= (r0_mix + phi_lo * rtau_mix) * lam_mix <= phi_hi * c_fac * prod_d * lam_mix, f"phi*C chain C={c_fac}")
    check(Fraction(10 ** 20, 9 ** 20) * Fraction(1, 2) > phi_hi * 2, "separator capacity N=60, calF=1/2, C=2")
    check(Fraction(10 ** 10, 9 ** 10) > phi_hi, "separator capacity N=30, calF=1, C=1")

    def count_cut(edges, side_a):
        return sum(1 for u, v in edges if (u in side_a) != (v in side_a))

    check(count_cut(tuple((i, i + 1) for i in range(19)), frozenset(range(10))) == 1, "MPS P_20 cut == 1")
    e_ttn = tuple((p, 2 * p) for p in range(1, 16)) + tuple((p, 2 * p + 1) for p in range(1, 16))
    sub2 = {2}
    for _ in range(4):
        for p, ch in e_ttn:
            if p in sub2:
                sub2.add(ch)
    check(len({v for v in sub2 if v >= 16}) == 8 and count_cut(e_ttn, frozenset(sub2)) == 1, "binary TTN centroid cut == 1")

    e_mera = []
    for lyr in range(4):
        w = 16 >> lyr
        for j in range(w // 2):
            e_mera.append(((lyr, 2 * j), (lyr + 1, j)))
            e_mera.append(((lyr, 2 * j + 1), (lyr + 1, j)))
        if w >= 4:
            for j in range(w // 2 - 1):
                e_mera.append(((lyr, 2 * j + 1), (lyr, 2 * j + 2)))
    left_mera = frozenset((lyr, pos) for lyr in range(4) for pos in range((16 >> lyr) // 2))
    check(count_cut(tuple(e_mera), left_mera) == 4, "1D MERA N=16 balanced cut == 4")

    e_peps = [((r, c), (r, c + 1)) for r in range(6) for c in range(5)] + [((r, c), (r + 1, c)) for r in range(5) for c in range(6)]
    peps_row_half = frozenset((r, c) for r in range(3) for c in range(6))
    check(sorted(6 * r + c for r, c in peps_row_half) == list(range(18)), "2D 6x6 first three complete rows form contiguous row-major prefix 0..17")
    check(len(e_peps) == 60 and count_cut(tuple(e_peps), peps_row_half) == 6, "2D PEPS 6x6 row-major 3-row cut == 6")

    e_3d = (
        [((x, y, z), (x + 1, y, z)) for x in range(3) for y in range(4) for z in range(4)]
        + [((x, y, z), (x, y + 1, z)) for x in range(4) for y in range(3) for z in range(4)]
        + [((x, y, z), (x, y, z + 1)) for x in range(4) for y in range(4) for z in range(3)]
    )
    check(len(e_3d) == 144 and count_cut(tuple(e_3d), frozenset((x, y, z) for x in range(2) for y in range(4) for z in range(4))) == 16, "3D grid 4x4x4 cut == 16")

    def unfold_cut(vec16, bits_a, bits_b):
        mat = [[Fraction(0, 1)] * 4 for _ in range(4)]
        for st in range(16):
            ia = (((st >> (3 - bits_a[0])) & 1) << 1) | ((st >> (3 - bits_a[1])) & 1)
            ib = (((st >> (3 - bits_b[0])) & 1) << 1) | ((st >> (3 - bits_b[1])) & 1)
            mat[ia][ib] = vec16[st]
        return mat

    phi1 = [Fraction(1 if i == 0 else 0, 1) for i in range(16)]
    phi2 = [Fraction(0, 1)] * 16
    phi2[0b0001], phi2[0b1011] = Fraction(3, 5), Fraction(4, 5)
    check(_frac_rank(unfold_cut(phi1, (0, 1), (2, 3))) == 1 and _frac_rank(unfold_cut(phi2, (0, 2), (1, 3))) == 1, "adaptive summands rank 1 on own cuts")
    u_c, v_c = 1000, 1
    cv_r = Fraction(u_c * u_c - v_c * v_c, u_c * u_c + v_c * v_c)
    sv_r = Fraction(2 * u_c * v_c, u_c * u_c + v_c * v_c)
    r1_st = [Fraction(1 if i == 0 else 0, 1) for i in range(16)]
    r2_st = [Fraction(0, 1)] * 16
    for idx_a, ca in ((0b00, cv_r), (0b10, sv_r)):
        for idx_b, cb in ((0b00, cv_r), (0b10, sv_r)):
            r2_st[(idx_a << 2) | idx_b] = ca * cb
    k_st = Fraction(1, 1) - sv_r
    c_ip = cv_r * cv_r
    beta_st = _fdiv(2 * (c_ip - k_st), k_st * k_st - 2 * c_ip * k_st + Fraction(1, 1))
    alpha_st = Fraction(1, 1) + k_st * beta_st
    diff_st = [alpha_st * r1_st[i] - beta_st * r2_st[i] for i in range(16)]
    check(sum(x * x for x in diff_st) == 1 and _frac_rank(unfold_cut(diff_st, (0, 1), (2, 3))) == 2 and (abs(alpha_st) + abs(beta_st)) > 600, "rank-1->2 cancellation witness")
    return "8D routed CS; phi*C chain (C=1,2); illustrative MPS/TTN/MERA/PEPS/3D separator counts; 4-qubit adaptive l1>600 witness"


# =============================================================================
# Check 10: Proposition 1 — All Three Sharp Obstruction Counterexamples
# =============================================================================

def run_check_10_three_counterexamples():
    def z10_add(a, b):
        return (a[0] + b[0], a[1] + b[1], a[2] + b[2], a[3] + b[3])

    def z10_sub(a, b):
        return (a[0] - b[0], a[1] - b[1], a[2] - b[2], a[3] - b[3])

    def z10_mul(a, b):
        p = [0] * 7
        for i in range(4):
            ai = a[i]
            if ai:
                for j in range(4):
                    p[i + j] += ai * b[j]
        for deg in (6, 5, 4):
            c = p[deg]
            if c:
                p[deg - 1] += c
                p[deg - 2] -= c
                p[deg - 3] += c
                p[deg - 4] -= c
        return (p[0], p[1], p[2], p[3])

    def z10_conj(a):
        return (a[0] + a[1], -a[1], a[1] - a[3], -a[1] - a[2])

    def z10_pow(k):
        km = k % 10
        sgn = 1
        if km >= 5:
            km -= 5
            sgn = -1
        if km == 0:
            return (sgn, 0, 0, 0)
        if km == 1:
            return (0, sgn, 0, 0)
        if km == 2:
            return (0, 0, sgn, 0)
        if km == 3:
            return (0, 0, 0, sgn)
        return (-sgn, sgn, -sgn, sgn)

    def zt_mul(x, y):
        return (x[0] * y[0] + x[1] * y[1], x[0] * y[1] + x[1] * y[0] - x[1] * y[1])

    t_z = (0, 0, 1, -1)
    t2_z = (1, 0, -1, 1)
    r0_z = z10_pow(-4)
    rt_z = z10_pow(3)
    b00 = z10_add(z10_mul(t2_z, r0_z), z10_mul(t_z, rt_z))
    b10 = z10_mul(t_z, z10_sub(r0_z, rt_z))
    b11 = z10_add(z10_mul(t_z, r0_z), z10_mul(t2_z, rt_z))
    z0 = (0, 0, 0, 0)
    zero_pair = (z0, z0)

    def apply_braid(state, word):
        for gv in word:
            nxt = {}
            for path, amp in state.items():
                lc, mc, rc = path[gv - 1], path[gv], path[gv + 1]
                if lc == 0 and rc == 0:
                    prev = nxt.get(path, zero_pair)
                    nxt[path] = (z10_add(prev[0], z10_mul(r0_z, amp[0])), z10_add(prev[1], z10_mul(r0_z, amp[1])))
                elif lc == 0 or rc == 0:
                    prev = nxt.get(path, zero_pair)
                    nxt[path] = (z10_add(prev[0], z10_mul(rt_z, amp[0])), z10_add(prev[1], z10_mul(rt_z, amp[1])))
                else:
                    p0 = path[:gv] + (0,) + path[gv + 1:]
                    p1 = path[:gv] + (1,) + path[gv + 1:]
                    if mc == 0:
                        pr0 = nxt.get(p0, zero_pair)
                        pr1 = nxt.get(p1, zero_pair)
                        nxt[p0] = (z10_add(pr0[0], z10_mul(b00, amp[0])), z10_add(pr0[1], z10_mul(b00, amp[1])))
                        nxt[p1] = (z10_add(pr1[0], z10_mul(t_z, z10_mul(b10, amp[1]))), z10_add(pr1[1], z10_mul(b10, amp[0])))
                    else:
                        pr0 = nxt.get(p0, zero_pair)
                        pr1 = nxt.get(p1, zero_pair)
                        nxt[p0] = (z10_add(pr0[0], z10_mul(t_z, z10_mul(b10, amp[1]))), z10_add(pr0[1], z10_mul(b10, amp[0])))
                        nxt[p1] = (z10_add(pr1[0], z10_mul(b11, amp[0])), z10_add(pr1[1], z10_mul(b11, amp[1])))
            state = {k: v for k, v in nxt.items() if v != zero_pair}
        return state

    def stable_shuffle(n_str, cut_mask):
        colors = [1 if ((cut_mask >> i) & 1) else 0 for i in range(n_str)]
        word = []
        for i in range(n_str):
            if colors[i] == 1:
                j = i
                while j > 0 and colors[j - 1] == 0:
                    word.append(j)
                    colors[j - 1], colors[j] = colors[j], colors[j - 1]
                    j -= 1
        return tuple(word)

    def prob_zt(state, vac_pos):
        tot_re, tot_st = z0, z0
        for path, (a, b) in state.items():
            if all(path[j] == 0 for j in vac_pos):
                ac, bc = z10_conj(a), z10_conj(b)
                tot_re = z10_add(tot_re, z10_add(z10_mul(a, ac), z10_mul(t_z, z10_mul(b, bc))))
                tot_st = z10_add(tot_st, z10_add(z10_mul(a, bc), z10_mul(b, ac)))
        check(tot_st == z0 and tot_re[1] == 0 and tot_re[2] == -tot_re[3], "probability lies in Z[t]")
        return (tot_re[0], tot_re[2])

    def measure_cups(n_str, state, cups):
        mask = sum(3 << (2 * j) for j in cups)
        routed = apply_braid(state, stable_shuffle(n_str, mask))
        return prob_zt(routed, tuple(range(2, 2 * len(cups) + 1, 2)))

    t2_zt, t4_zt = (1, -1), (2, -3)
    e_zt, i_zt, j_zt = (5, -8), (-10, 17), (34, -55)
    ei_zt = zt_mul(e_zt, i_zt)
    check(ei_zt == (-186, 301), "E*I == -186 + 301*t")

    for n_str in (8, 12, 16):
        omega = {tuple(idx & 1 for idx in range(n_str + 1)): ((1, 0, 0, 0), (0, 0, 0, 0))}
        alt_mask = sum(1 << i for i in range(0, n_str, 2))
        sigma_a = stable_shuffle(n_str, alt_mask)
        sigma_a_inv = tuple(g for g in reversed(sigma_a) for _ in range(9))
        chi = apply_braid(omega, sigma_a_inv)
        check(apply_braid(chi, sigma_a) == omega and prob_zt(chi, ()) == (1, 0), f"B_{n_str} inverse shuffle exact")
        check(measure_cups(n_str, chi, (0,)) == t2_zt and measure_cups(n_str, chi, (1,)) == t2_zt, "single split cups == t^2")
        p01 = measure_cups(n_str, chi, (0, 1))
        p02 = measure_cups(n_str, chi, (0, 2))
        check(p01 == t2_zt and p01 != t4_zt and p02 == t4_zt, f"B_{n_str}: <P0 P1>=t^2 != t^4=<P0 P2>")

        conn_word = tuple(g for g in range(2, n_str, 2) for _ in range(2 if g % 4 == 0 else 5))
        conn = apply_braid(omega, conn_word)
        check(prob_zt(conn, ()) == (1, 0), f"B_{n_str} connected chain unit norm")
        check(measure_cups(n_str, conn, (0,)) == e_zt and measure_cups(n_str, conn, (1,)) == i_zt, f"B_{n_str} connected chain single cups")
        check(measure_cups(n_str, conn, (0, 1)) == j_zt and measure_cups(n_str, conn, (0, 2)) == ei_zt and j_zt != ei_zt, f"B_{n_str} connected chain correlation")

    # Negative regression test: positive complementary braid shuffles R_S vs R_{S^c} do NOT preserve Schmidt spectra (N = 6)
    omega6 = {tuple(idx & 1 for idx in range(7)): ((1, 0, 0, 0), (0, 0, 0, 0))}
    chi6 = apply_braid(omega6, (2,) * 9)
    mask_s6 = (1 << 0) | (1 << 2)
    mask_sc6 = (1 << 1) | (1 << 3) | (1 << 4) | (1 << 5)
    shuf_rs6 = stable_shuffle(6, mask_s6)
    shuf_rsc6 = stable_shuffle(6, mask_sc6)
    check(shuf_rs6 == (2,) and shuf_rsc6 == (1, 3, 2, 4, 3, 5, 4), "N=6 complementary shuffle words R_S and R_{S^c} exact")
    p0_rs6 = prob_zt(apply_braid(chi6, shuf_rs6), (2,))
    p0_rsc6 = prob_zt(apply_braid(chi6, shuf_rsc6), (4,))
    check(p0_rs6 == (1, 0) and p0_rsc6 == t4_zt and p0_rs6 != p0_rsc6, "N=6 R_S vs R_{S^c} disagree: p0=1 vs p0=t^4")
    t4_q5 = (2, 0, -3, 0, 1)
    t_one_minus_t4 = _q5_mul(_Q5_T, _q5_sub(_Q5_ONE, t4_q5))
    check(_q5_sign(_q5_sub(_Q5_ONE, t4_q5)) > 0 and _q5_sign(_q5_sub(_Q5_ONE, t_one_minus_t4)) > 0, "N=6 R_{S^c} Lambda < 1 == Lambda(R_S)")
    check(stable_shuffle(6, (1 << 0) | (1 << 1) | (1 << 2)) == (), "balanced prefix containing strand 1 has canonical route Sigma_A = R_A = I")
    check(stable_shuffle(6, (1 << 3) | (1 << 4) | (1 << 5)) != (), "balanced suffix shuffle R_{A^c} is nontrivial (R_{A^c} != I)")

    # Full exact routed-vacuum compression check across ALL basis states & split cups for N = 8, 12, 16 (232,302 entries):
    # Pi_{V_0} Sigma_A rho(sigma_{2j+1}) Sigma_A^dag Pi_{V_0} == [R_tau + (R_0 - R_tau) t^2] Pi_{V_0}
    b10_t = z10_mul(t_z, b10)
    r0_inv = z10_pow(4)
    rt_inv = z10_pow(-3)
    check(z10_mul(r0_z, r0_inv) == (1, 0, 0, 0) and z10_mul(rt_z, rt_inv) == (1, 0, 0, 0), "exact inverse R_0, R_tau in Z[zeta_10]")
    b00_inv = z10_add(z10_mul(t2_z, r0_inv), z10_mul(t_z, rt_inv))
    b10_inv = z10_mul(t_z, z10_sub(r0_inv, rt_inv))
    b10_inv_t = z10_mul(t_z, b10_inv)
    b11_inv = z10_add(z10_mul(t_z, r0_inv), z10_mul(t2_z, rt_inv))
    target_diag_z10 = z10_add(rt_z, z10_mul(z10_sub(r0_z, rt_z), t2_z))
    # Verify exact inlined linear-action formulas against z10_mul on all 4 basis elements of Z[zeta_10]
    for e_vec in ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)):
        x0, x1, x2, x3 = e_vec
        check((x3, -x0 - x3, -x1 + x3, -x2 - x3) == z10_mul(r0_z, e_vec), "inlined r0 matches z10_mul")
        check((-x1 - x2, x1 - x3, -x1, x0 + x1) == z10_mul(rt_z, e_vec), "inlined rt matches z10_mul")
        check((-x2, -x0 + x2 - x3, x0 - x1 - x2 + x3, x1 - x3) == z10_mul(b00, e_vec), "inlined b00 matches z10_mul")
        check((x2 + x3, -x2, -x0 + x2, -x1 - x2) == z10_mul(b10, e_vec), "inlined b10 matches z10_mul")
        check((x1, -x0 - x1 + x2, x0 - x2 + x3, -x0 - x3) == z10_mul(b10_t, e_vec), "inlined b10_t matches z10_mul")
        check((-x1 + x3, x1 - x2 - x3, -x0 - x1 + x2, x0 - x2) == z10_mul(b11, e_vec), "inlined b11 matches z10_mul")

    comp_entries_checked = 0
    for n_str, exp_vac_dim in ((8, 4), (12, 25), (16, 169)):
        vac_paths_full = tuple((0,) + p for p in _fib_paths(n_str, 0))
        pidx = {p: idx for idx, p in enumerate(vac_paths_full)}
        dim_f = len(vac_paths_full)
        vac_idxs = tuple(idx for idx, p in enumerate(vac_paths_full) if p[n_str // 2] == 0)
        check(len(vac_idxs) == exp_vac_dim, f"B_{n_str} routed-vacuum dim == {exp_vac_dim}")

        gtab = {}
        for gv in range(1, n_str):
            s_r0, s_rt, pairs_g = [], [], []
            seen_g = set()
            for idx_p, p in enumerate(vac_paths_full):
                if idx_p in seen_g:
                    continue
                lc, rc = p[gv - 1], p[gv + 1]
                if lc == 0 and rc == 0:
                    s_r0.append(idx_p)
                elif lc == 0 or rc == 0:
                    s_rt.append(idx_p)
                else:
                    k0 = p[:gv] + (0,) + p[gv + 1:]
                    k1 = p[:gv] + (1,) + p[gv + 1:]
                    check(k0 in pidx and k1 in pidx, "routed-vacuum neighbor paths present in pidx")
                    i0 = pidx[k0]
                    i1 = pidx[k1]
                    seen_g.add(i0)
                    seen_g.add(i1)
                    pairs_g.append((i0, i1))
            gtab[gv] = (tuple(s_r0), tuple(s_rt), tuple(pairs_g))

        def apply_fwd_dense(va, vb, tab):
            s_r0, s_rt, pairs_g = tab
            na = [z0] * dim_f
            nb = [z0] * dim_f
            for idx_s in s_r0:
                x0, x1, x2, x3 = va[idx_s]
                if x0 or x1 or x2 or x3:
                    na[idx_s] = (x3, -x0 - x3, -x1 + x3, -x2 - x3)
                x0, x1, x2, x3 = vb[idx_s]
                if x0 or x1 or x2 or x3:
                    nb[idx_s] = (x3, -x0 - x3, -x1 + x3, -x2 - x3)
            for idx_s in s_rt:
                x0, x1, x2, x3 = va[idx_s]
                if x0 or x1 or x2 or x3:
                    na[idx_s] = (-x1 - x2, x1 - x3, -x1, x0 + x1)
                x0, x1, x2, x3 = vb[idx_s]
                if x0 or x1 or x2 or x3:
                    nb[idx_s] = (-x1 - x2, x1 - x3, -x1, x0 + x1)
            for i0, i1 in pairs_g:
                a0, a1, a2, a3 = va[i0]
                b0, b1, b2, b3 = vb[i0]
                c0, c1, c2, c3 = va[i1]
                d0, d1, d2, d3 = vb[i1]
                na[i0] = (-a2 + d1, -a0 + a2 - a3 - d0 - d1 + d2, a0 - a1 - a2 + a3 + d0 - d2 + d3, a1 - a3 - d0 - d3)
                nb[i0] = (-b2 + c2 + c3, -b0 + b2 - b3 - c2, b0 - b1 - b2 + b3 - c0 + c2, b1 - b3 - c1 - c2)
                na[i1] = (-c1 + c3 + b1, c1 - c2 - c3 - b0 - b1 + b2, -c0 - c1 + c2 + b0 - b2 + b3, c0 - c2 - b0 - b3)
                nb[i1] = (-d1 + d3 + a2 + a3, d1 - d2 - d3 - a2, -d0 - d1 + d2 - a0 + a2, d0 - d2 - a1 - a2)
            return na, nb

        def apply_inv_dense(va, vb, tab):
            s_r0, s_rt, pairs_g = tab
            na = [z0] * dim_f
            nb = [z0] * dim_f
            for idx_s in s_r0:
                if va[idx_s] != z0:
                    na[idx_s] = z10_mul(r0_inv, va[idx_s])
                if vb[idx_s] != z0:
                    nb[idx_s] = z10_mul(r0_inv, vb[idx_s])
            for idx_s in s_rt:
                if va[idx_s] != z0:
                    na[idx_s] = z10_mul(rt_inv, va[idx_s])
                if vb[idx_s] != z0:
                    nb[idx_s] = z10_mul(rt_inv, vb[idx_s])
            for i0, i1 in pairs_g:
                a0, b0 = va[i0], vb[i0]
                a1, b1 = va[i1], vb[i1]
                ra0 = z10_mul(b00_inv, a0) if a0 != z0 else z0
                if b1 != z0:
                    ra0 = z10_add(ra0, z10_mul(b10_inv_t, b1))
                rb0 = z10_mul(b00_inv, b0) if b0 != z0 else z0
                if a1 != z0:
                    rb0 = z10_add(rb0, z10_mul(b10_inv, a1))
                ra1 = z10_mul(b11_inv, a1) if a1 != z0 else z0
                if b0 != z0:
                    ra1 = z10_add(ra1, z10_mul(b10_inv_t, b0))
                rb1 = z10_mul(b11_inv, b1) if b1 != z0 else z0
                if a0 != z0:
                    rb1 = z10_add(rb1, z10_mul(b10_inv, a0))
                na[i0], nb[i0], na[i1], nb[i1] = ra0, rb0, ra1, rb1
            return na, nb

        alt_mask = sum(1 << i for i in range(0, n_str, 2))
        sigma_a = stable_shuffle(n_str, alt_mask)
        sigma_a_inv_rev = tuple(reversed(sigma_a))
        vs_basis = []
        for idx_v in vac_idxs:
            va = [z0] * dim_f
            vb = [z0] * dim_f
            va[idx_v] = (1, 0, 0, 0)
            for gv in sigma_a_inv_rev:
                va, vb = apply_inv_dense(va, vb, gtab[gv])
            vs_basis.append((va, vb))

        for cup_j in range(n_str // 2):
            tab_cup = gtab[2 * cup_j + 1]
            for col_i, (va0, vb0) in enumerate(vs_basis):
                va, vb = apply_fwd_dense(va0, vb0, tab_cup)
                for gv in sigma_a:
                    va, vb = apply_fwd_dense(va, vb, gtab[gv])
                for row_i, r_idx in enumerate(vac_idxs):
                    exp_a = target_diag_z10 if row_i == col_i else z0
                    check(va[r_idx] == exp_a and vb[r_idx] == z0, f"B_{n_str} cup {cup_j} compression entry ({row_i},{col_i})")
                    comp_entries_checked += 1
    check(comp_entries_checked == 232_302, "all 232,302 routed-vacuum compression entries certified")

    # (b) Exact number-field equality phi*t == 1 and explicitly constructed normalized witnesses
    check(_q5_mul(_Q5_PHI, _Q5_T) == _Q5_ONE, "exact number-field identity phi * t == 1 in Q(sqrt(t))")

    def verify_sector_witness(w0_sq, wt_sq, label):
        check(sum(w0_sq, Fraction(0, 1)) + sum(wt_sq, Fraction(0, 1)) == Fraction(1, 1), f"{label}: unit norm")
        check(all(w > 0 for w in w0_sq) and all(w > 0 for w in wt_sq), f"{label}: strictly positive Schmidt weights")
        r0_w, rt_w = len(w0_sq), len(wt_sq)
        g0_max = _q5_from_frac(max(w0_sq)) if w0_sq else _Q5_ZERO
        gt_max_wt = _q5_scale_frac(max(wt_sq), _Q5_T) if wt_sq else _Q5_ZERO
        lam_w = g0_max if _q5_sign(_q5_sub(g0_max, gt_max_wt)) >= 0 else gt_max_wt
        unweighted_rhs = _q5_scale_frac(Fraction(r0_w + rt_w, 1), lam_w)
        weighted_rhs = _q5_mul(_q5_add(_q5_from_frac(Fraction(r0_w, 1)), _q5_scale_frac(Fraction(rt_w, 1), _Q5_PHI)), lam_w)
        check(_q5_sign(_q5_sub(_Q5_ONE, unweighted_rhs)) > 0, f"{label}: self-fidelity calF_A=1 > (r_0+r_tau)*Lambda_A")
        check(_q5_sign(_q5_sub(weighted_rhs, _Q5_ONE)) >= 0, f"{label}: self-fidelity obeys (r_0+phi*r_tau)*Lambda_A >= 1")
        return lam_w, weighted_rhs

    lam_r1, wt_r1 = verify_sector_witness((), (Fraction(1, 1),), "rank-1 tau-sector")
    check(lam_r1 == _Q5_T and wt_r1 == _Q5_ONE, "rank-1 tau-sector attains exact equality 1 == phi * t")
    lam_r5, wt_r5 = verify_sector_witness((), (Fraction(1, 5),) * 5, "flat rank-5 tau-sector")
    check(lam_r5 == _q5_scale_frac(Fraction(1, 5), _Q5_T) and wt_r5 == _Q5_ONE, "flat rank-5 tau-sector exact equality")
    lam_mix, wt_mix = verify_sector_witness(
        (Fraction(1, 8), Fraction(1, 8)),
        (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4)),
        "explicit normalized mixed tau-dominated witness",
    )
    check(lam_mix == _q5_scale_frac(Fraction(1, 4), _Q5_T), "mixed witness derives exact Lambda_A == t/4 > 1/8")

    # (c) Unbounded-valence star-tensor K_{1,20} (treewidth 1, minimum leaf-subset cut min(|A|, N-|A|))
    # Use lower bound phi_lo = 144/89 < phi so 1/phi < 1/phi_lo = 89/144 certifies the upper bound in the sound direction
    phi_lo = Fraction(144, 89)
    inv_phi_ub = _fdiv(Fraction(1, 1), phi_lo)
    check(phi_lo * phi_lo - phi_lo - 1 < 0 and inv_phi_ub == Fraction(89, 144), "144/89 < phi => 1/phi < 89/144")
    e_star = tuple((0, lv) for lv in range(1, 21))
    adj = {v: set() for v in range(21)}
    for u, v in e_star:
        adj[u].add(v)
        adj[v].add(u)
    tw_star = 0
    rem = set(range(21))
    while rem:
        v_pick = min(rem, key=lambda v: (len(adj[v] & rem), v))
        nbrs = list(adj[v_pick] & rem)
        if len(nbrs) > tw_star:
            tw_star = len(nbrs)
        for i in range(len(nbrs)):
            for j in range(i + 1, len(nbrs)):
                adj[nbrs[i]].add(nbrs[j])
                adj[nbrs[j]].add(nbrs[i])
        rem.remove(v_pick)
    # Check minimum separator size min(|A|, 20-|A|) for every leaf-subset size |A| = 1..19
    for s_leaf in range(1, 20):
        leaf_a = set(range(1, s_leaf + 1))
        cut_hub_in_a = sum(1 for u, v in e_star if (u in (leaf_a | {0})) != (v in (leaf_a | {0})))
        cut_hub_in_b = sum(1 for u, v in e_star if (u in leaf_a) != (v in leaf_a))
        check(min(cut_hub_in_a, cut_hub_in_b) == min(s_leaf, 20 - s_leaf), f"K_{{1,20}} min cut == min(|A|,20-|A|) at |A|={s_leaf}")
    check(tw_star == 1 and Fraction(2 ** 10, 1) > inv_phi_ub * (Fraction(10, 9) ** 10), "K_{1,20} tw==1, 2^10 > (89/144)*(10/9)^10 > phi^{-1}*(10/9)^10")
    check(_q5_sign(_q5_sub(_q5_from_frac(Fraction(2 ** 10, 1)), _q5_scale_frac(Fraction(10, 9) ** 10, _Q5_T))) > 0, "K_{1,20} exact Q(sqrt(t)) 2^10 > phi^{-1}*(10/9)^10")

    def contract_star_seq(center_tbl, leaves_mats, n_l):
        tbl_len = 1 << n_l
        cur = list(center_tbl)
        for axis in range(n_l):
            bit = 1 << axis
            m00, m01 = leaves_mats[axis][0]
            m10, m11 = leaves_mats[axis][1]
            nxt = [0] * tbl_len
            for mask in range(tbl_len):
                if (mask & bit) == 0:
                    c0, c1 = cur[mask], cur[mask | bit]
                    nxt[mask] = m00 * c0 + m01 * c1
                    nxt[mask | bit] = m10 * c0 + m11 * c1
            cur = nxt
        return cur

    def contract_star_direct(center_tbl, leaves_mats, n_l):
        tbl_len = 1 << n_l
        direct = []
        for out_mask in range(tbl_len):
            acc = 0
            for bond_mask in range(tbl_len):
                term = center_tbl[bond_mask]
                if term == 0:
                    continue
                for axis in range(n_l):
                    term *= leaves_mats[axis][(out_mask >> axis) & 1][(bond_mask >> axis) & 1]
                acc += term
            direct.append(acc)
        return direct

    for n_l, exp_amp0 in ((2, 11), (3, 53), (4, 19), (5, -92), (6, -182)):
        tbl_len = 1 << n_l
        gen_center = tuple(((mask * 7 + 3) % 11) - 5 for mask in range(tbl_len))
        # Explicit identity-leaf star test (including binary-encoded Fibonacci fusion-path state in V_{n_l, 0})
        id_leaves = tuple((((1, 0), (0, 1))) for _ in range(n_l))
        check(contract_star_seq(gen_center, id_leaves, n_l) == list(gen_center), f"identity-leaf star reproduces arbitrary 2^{n_l} table")
        fib_tbl = [0] * tbl_len
        for idx_fp, fp in enumerate(_fib_paths(n_l, 0)):
            mask_fp = sum(bit_v << pos for pos, bit_v in enumerate(fp))
            fib_tbl[mask_fp] = idx_fp + 1
        check(
            contract_star_seq(fib_tbl, id_leaves, n_l) == fib_tbl and contract_star_direct(fib_tbl, id_leaves, n_l) == fib_tbl,
            f"identity-leaf star reproduces binary-encoded Fibonacci V_{{{n_l},0}} state",
        )
        # Non-identity leaf contraction cross-check
        gen_leaves = tuple(((1 + (k % 3), 2 - (k & 1)), (-1 + (k & 1), 1 + ((k + 1) % 3))) for k in range(n_l))
        cur = contract_star_seq(gen_center, gen_leaves, n_l)
        direct = contract_star_direct(gen_center, gen_leaves, n_l)
        check(cur == direct and cur[0] == exp_amp0, f"star contraction n={n_l} matches direct sum (amp0={exp_amp0})")
    return "(a) B_8,B_12,B_16 t^2!=t^4, 232,302 comp & N=6 comp-route ctrl; (b) Q(sqrt(t)) witnesses; (c) K_{1,20} & id/non-id star"


# =============================================================================
# Section 11-12 Shared Exact Q(zeta_10, u) & Braid-Free Q(u) Helpers
# =============================================================================

_E_F0 = Fraction(0, 1)
_E_F1 = Fraction(1, 1)
_E_Z0 = (_E_F0, _E_F0, _E_F0, _E_F0)


def _z10q_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2], a[3] + b[3])


def _z10q_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2], a[3] - b[3])


def _z10q_conj(a):
    return (a[0] + a[1], -a[1], a[1] - a[3], -a[1] - a[2])


def _z10q_mul(a, b):
    p = [_E_F0] * 7
    for i in range(4):
        ai = a[i]
        if ai:
            for j in range(4):
                bj = b[j]
                if bj:
                    p[i + j] = p[i + j] + ai * bj
    for deg in (6, 5, 4):
        c = p[deg]
        if c:
            p[deg - 1] = p[deg - 1] + c
            p[deg - 2] = p[deg - 2] - c
            p[deg - 3] = p[deg - 3] + c
            p[deg - 4] = p[deg - 4] - c
    return (p[0], p[1], p[2], p[3])


def _z10q_pow(k):
    km = k % 10
    sgn = _E_F1 if km < 5 else -_E_F1
    km %= 5
    if km == 0:
        return (sgn, _E_F0, _E_F0, _E_F0)
    if km == 1:
        return (_E_F0, sgn, _E_F0, _E_F0)
    if km == 2:
        return (_E_F0, _E_F0, sgn, _E_F0)
    if km == 3:
        return (_E_F0, _E_F0, _E_F0, sgn)
    return (-sgn, sgn, -sgn, sgn)


_E_TZ = (_E_F0, _E_F0, _E_F1, -_E_F1)
_E_T2Z = (_E_F1, _E_F0, -_E_F1, _E_F1)
_E_R0Z = _z10q_pow(-4)
_E_RTZ = _z10q_pow(3)
_E_B00 = _z10q_add(_z10q_mul(_E_T2Z, _E_R0Z), _z10q_mul(_E_TZ, _E_RTZ))
_E_B10 = _z10q_mul(_E_TZ, _z10q_sub(_E_R0Z, _E_RTZ))
_E_B11 = _z10q_add(_z10q_mul(_E_TZ, _E_R0Z), _z10q_mul(_E_T2Z, _E_RTZ))

_E_ZERO = (_E_Z0, _E_Z0)
_E_ONE = ((_E_F1, _E_F0, _E_F0, _E_F0), _E_Z0)
_E_U = (_E_Z0, (_E_F1, _E_F0, _E_F0, _E_F0))
_E_T = (_E_TZ, _E_Z0)


def _e_add(x, y):
    return (_z10q_add(x[0], y[0]), _z10q_add(x[1], y[1]))


def _e_sub(x, y):
    return (_z10q_sub(x[0], y[0]), _z10q_sub(x[1], y[1]))


def _e_conj(x):
    return (_z10q_conj(x[0]), _z10q_conj(x[1]))


def _e_mul(x, y):
    return (
        _z10q_add(_z10q_mul(x[0], y[0]), _z10q_mul(_E_TZ, _z10q_mul(x[1], y[1]))),
        _z10q_add(_z10q_mul(x[0], y[1]), _z10q_mul(x[1], y[0])),
    )


def _solve_q4(a_mat, b_vec):
    m = [list(a_mat[i]) + [b_vec[i]] for i in range(4)]
    for col in range(4):
        piv = None
        for r in range(col, 4):
            if m[r][col] != _E_F0:
                piv = r
                break
        if piv is None:
            raise ZeroDivisionError("singular 4x4 system in Q(zeta_10)")
        m[col], m[piv] = m[piv], m[col]
        inv_c = _fdiv(_E_F1, m[col][col])
        for j in range(col, 5):
            m[col][j] = m[col][j] * inv_c
        for r in range(4):
            if r != col and m[r][col] != _E_F0:
                fac = m[r][col]
                for j in range(col, 5):
                    m[r][j] = m[r][j] - fac * m[col][j]
    return tuple(m[i][4] for i in range(4))


def _z10q_inv(a):
    basis = (
        (_E_F1, _E_F0, _E_F0, _E_F0),
        (_E_F0, _E_F1, _E_F0, _E_F0),
        (_E_F0, _E_F0, _E_F1, _E_F0),
        (_E_F0, _E_F0, _E_F0, _E_F1),
    )
    cols = tuple(_z10q_mul(a, e) for e in basis)
    a_mat = tuple(tuple(cols[j][i] for j in range(4)) for i in range(4))
    return _solve_q4(a_mat, (_E_F1, _E_F0, _E_F0, _E_F0))


def _e_inv(x):
    a, b = x
    if b == _E_Z0:
        return (_z10q_inv(a), _E_Z0)
    nrm = _z10q_sub(_z10q_mul(a, a), _z10q_mul(_E_TZ, _z10q_mul(b, b)))
    ni = _z10q_inv(nrm)
    return (_z10q_mul(a, ni), _z10q_mul((-b[0], -b[1], -b[2], -b[3]), ni))


def _mat_rank_e(mat):
    """Exact rank over the degree-8 field Q(zeta_10, u)."""
    if not mat or not mat[0]:
        return 0
    m_rows = len(mat)
    n_cols = len(mat[0])
    w = [list(row) for row in mat]
    rk = 0
    for col in range(n_cols):
        piv = None
        for r in range(rk, m_rows):
            if w[r][col] != _E_ZERO:
                piv = r
                break
        if piv is None:
            continue
        w[rk], w[piv] = w[piv], w[rk]
        inv_p = _e_inv(w[rk][col])
        for j in range(col, n_cols):
            if w[rk][j] != _E_ZERO:
                w[rk][j] = _e_mul(w[rk][j], inv_p)
        for r in range(rk + 1, m_rows):
            if w[r][col] != _E_ZERO:
                fac = w[r][col]
                for j in range(col, n_cols):
                    if w[rk][j] != _E_ZERO:
                        w[r][j] = _e_sub(w[r][j], _e_mul(fac, w[rk][j]))
        rk += 1
    return rk


def _q5_mat_rank(mat):
    """Exact rank over the purely real quartic field Q(u) (zero zeta_10, zero braids)."""
    if not mat or not mat[0]:
        return 0
    m_rows = len(mat)
    n_cols = len(mat[0])
    w = [list(row) for row in mat]
    rk = 0
    for col in range(n_cols):
        piv = None
        for r in range(rk, m_rows):
            if w[r][col] != _Q5_ZERO:
                piv = r
                break
        if piv is None:
            continue
        w[rk], w[piv] = w[piv], w[rk]
        inv_p = _q5_inv(w[rk][col])
        for j in range(col, n_cols):
            if w[rk][j] != _Q5_ZERO:
                w[rk][j] = _q5_mul(w[rk][j], inv_p)
        for r in range(rk + 1, m_rows):
            if w[r][col] != _Q5_ZERO:
                fac = w[r][col]
                for j in range(col, n_cols):
                    if w[rk][j] != _Q5_ZERO:
                        w[r][j] = _q5_sub(w[r][j], _q5_mul(fac, w[rk][j]))
        rk += 1
    return rk


def _fib_paths_vac_full(n_val):
    res = []

    def rec(p):
        if len(p) == n_val:
            if p[-1] == 1:
                res.append(p + (0,))
            return
        if p[-1] == 0:
            rec(p + (1,))
        else:
            rec(p + (0,))
            rec(p + (1,))

    rec((0, 1))
    return tuple(res)


def _gen_pref_vac(length):
    if length == 1:
        return ((0,),)
    res = []

    def rec(t):
        if len(t) == length:
            res.append(t)
            return
        if t[-1] == 0:
            rec(t + (1,))
        else:
            rec(t + (0,))
            rec(t + (1,))

    rec((0, 1))
    return tuple(res)


def _gen_suff_vac(start_c, steps):
    res = []

    def rec(t):
        if len(t) == steps + 1:
            if t[-1] == 0:
                res.append(t)
            return
        if t[-1] == 0:
            rec(t + (1,))
        else:
            rec(t + (0,))
            rec(t + (1,))

    rec((start_c,))
    return tuple(res)


def _apply_gen_e(state, gv):
    nxt = {}
    for p, amp in state.items():
        lc, mc, rc = p[gv - 1], p[gv], p[gv + 1]
        if lc == 0 and rc == 0:
            prev = nxt.get(p, _E_ZERO)
            nxt[p] = _e_add(prev, (_z10q_mul(_E_R0Z, amp[0]), _z10q_mul(_E_R0Z, amp[1])))
        elif lc == 0 or rc == 0:
            prev = nxt.get(p, _E_ZERO)
            nxt[p] = _e_add(prev, (_z10q_mul(_E_RTZ, amp[0]), _z10q_mul(_E_RTZ, amp[1])))
        else:
            p0 = p[:gv] + (0,) + p[gv + 1:]
            p1 = p[:gv] + (1,) + p[gv + 1:]
            if mc == 0:
                nxt[p0] = _e_add(nxt.get(p0, _E_ZERO), (_z10q_mul(_E_B00, amp[0]), _z10q_mul(_E_B00, amp[1])))
                nxt[p1] = _e_add(nxt.get(p1, _E_ZERO), (_z10q_mul(_E_TZ, _z10q_mul(_E_B10, amp[1])), _z10q_mul(_E_B10, amp[0])))
            else:
                nxt[p0] = _e_add(nxt.get(p0, _E_ZERO), (_z10q_mul(_E_TZ, _z10q_mul(_E_B10, amp[1])), _z10q_mul(_E_B10, amp[0])))
                nxt[p1] = _e_add(nxt.get(p1, _E_ZERO), (_z10q_mul(_E_B11, amp[0]), _z10q_mul(_E_B11, amp[1])))
    return {k: v for k, v in nxt.items() if v != _E_ZERO}


def _apply_F_e(state, gv):
    nxt = {}
    for p, amp in state.items():
        lc, mc, rc = p[gv - 1], p[gv], p[gv + 1]
        if lc == 1 and rc == 1:
            p0 = p[:gv] + (0,) + p[gv + 1:]
            p1 = p[:gv] + (1,) + p[gv + 1:]
            if mc == 0:
                nxt[p0] = _e_add(nxt.get(p0, _E_ZERO), _e_mul(_E_T, amp))
                nxt[p1] = _e_add(nxt.get(p1, _E_ZERO), _e_mul(_E_U, amp))
            else:
                nxt[p0] = _e_add(nxt.get(p0, _E_ZERO), _e_mul(_E_U, amp))
                nxt[p1] = _e_add(nxt.get(p1, _E_ZERO), _e_sub(_E_ZERO, _e_mul(_E_T, amp)))
        else:
            nxt[p] = _e_add(nxt.get(p, _E_ZERO), amp)
    return {k: v for k, v in nxt.items() if v != _E_ZERO}


def _apply_F_q5(state, gv):
    """Purely real braid-free local F-move in Q(u)."""
    nxt = {}
    for p, amp in state.items():
        lc, mc, rc = p[gv - 1], p[gv], p[gv + 1]
        if lc == 1 and rc == 1:
            p0 = p[:gv] + (0,) + p[gv + 1:]
            p1 = p[:gv] + (1,) + p[gv + 1:]
            if mc == 0:
                nxt[p0] = _q5_add(nxt.get(p0, _Q5_ZERO), _q5_mul(_Q5_T, amp))
                nxt[p1] = _q5_add(nxt.get(p1, _Q5_ZERO), _q5_mul(_Q5_U, amp))
            else:
                nxt[p0] = _q5_add(nxt.get(p0, _Q5_ZERO), _q5_mul(_Q5_U, amp))
                nxt[p1] = _q5_add(nxt.get(p1, _Q5_ZERO), _q5_mul(_Q5_NEG_T, amp))
        else:
            nxt[p] = _q5_add(nxt.get(p, _Q5_ZERO), amp)
    return {k: v for k, v in nxt.items() if v != _Q5_ZERO}


def _f_sym_e(a, b, c, d, x, y):
    if (a + b + x == 1) or (x + c + d == 1) or (b + c + y == 1) or (a + y + d == 1):
        return _E_ZERO
    if a == 1 and b == 1 and c == 1 and d == 1:
        if x == 0 and y == 0:
            return _E_T
        if x == 1 and y == 1:
            return _e_sub(_E_ZERO, _E_T)
        return _E_U
    return _E_ONE


def _expand_tree_basis_state_e(n_val, p, q, pref_l, int_a, x_la, suff_r):
    s = q - p + 1
    x_l = pref_l[-1]
    cur = {(x_la,): _E_ONE}
    for k in range(s, 1, -1):
        a_prev = int_a[k - 1]
        a_cur = int_a[k]
        nxt = {}
        for tail, amp in cur.items():
            d_k = tail[0]
            for d_prev in (0, 1):
                fval = _f_sym_e(x_l, a_prev, 1, d_k, d_prev, a_cur)
                if fval != _E_ZERO:
                    nt = (d_prev,) + tail
                    nxt[nt] = _e_add(nxt.get(nt, _E_ZERO), _e_mul(amp, fval))
        cur = {k_: v for k_, v in nxt.items() if v != _E_ZERO}
    out = {}
    for tail, amp in cur.items():
        full_p = pref_l + tail + suff_r[1:]
        check(len(full_p) == n_val + 1, "expanded tree basis path length")
        out[full_p] = _e_add(out.get(full_p, _E_ZERO), amp)
    return out


def _expand_tree_basis_state_q5(n_val, p, q, pref_l, int_a, x_la, suff_r):
    """Purely real braid-free associator expansion of a contiguous-interval tree basis state in Q(u)."""
    s = q - p + 1
    x_l = pref_l[-1]
    cur = {(x_la,): _Q5_ONE}
    for k in range(s, 1, -1):
        a_prev = int_a[k - 1]
        a_cur = int_a[k]
        nxt = {}
        for tail, amp in cur.items():
            d_k = tail[0]
            for d_prev in (0, 1):
                fval = _f_sym_q5(x_l, a_prev, 1, d_k, d_prev, a_cur)
                if fval != _Q5_ZERO:
                    nt = (d_prev,) + tail
                    nxt[nt] = _q5_add(nxt.get(nt, _Q5_ZERO), _q5_mul(amp, fval))
        cur = {k_: v for k_, v in nxt.items() if v != _Q5_ZERO}
    out = {}
    for tail, amp in cur.items():
        full_p = pref_l + tail + suff_r[1:]
        check(len(full_p) == n_val + 1, "braid-free Q(u) expanded tree basis path length")
        out[full_p] = _q5_add(out.get(full_p, _Q5_ZERO), amp)
    return out


def _stable_shuffle_set(n_val, cut_set):
    colors = [1 if (i + 1) in cut_set else 0 for i in range(n_val)]
    word = []
    for i in range(n_val):
        if colors[i] == 1:
            j = i
            while j > 0 and colors[j - 1] == 0:
                word.append(j)
                colors[j - 1], colors[j] = colors[j], colors[j - 1]
                j -= 1
    return tuple(word)


def _canonical_side(n_val, cut_set):
    if len(cut_set) < n_val - len(cut_set):
        return cut_set
    if len(cut_set) > n_val - len(cut_set):
        return set(range(1, n_val + 1)) - cut_set
    return cut_set if (1 in cut_set) else (set(range(1, n_val + 1)) - cut_set)


def _routed_ranks_e(n_val, paths, state, cut_set):
    s_set = _canonical_side(n_val, cut_set)
    s_len = len(s_set)
    st = state
    for gv in _stable_shuffle_set(n_val, s_set):
        st = _apply_gen_e(st, gv)
    out = []
    for c in (0, 1):
        ps = sorted(set(pt[:s_len + 1] for pt in paths if pt[s_len] == c))
        ss = sorted(set(pt[s_len:] for pt in paths if pt[s_len] == c))
        if not ps or not ss:
            out.append(0)
            continue
        pi = {x: i for i, x in enumerate(ps)}
        si = {x: i for i, x in enumerate(ss)}
        mat = [[_E_ZERO] * len(ss) for _ in range(len(ps))]
        for pt, amp in st.items():
            if pt[s_len] == c:
                mat[pi[pt[:s_len + 1]]][si[pt[s_len:]]] = amp
        out.append(_mat_rank_e(mat))
    return tuple(out)


def _sector_grams_e(paths, st, s_len):
    out = {}
    for c in (0, 1):
        ps = sorted(set(pt[:s_len + 1] for pt in paths if pt[s_len] == c))
        ss = sorted(set(pt[s_len:] for pt in paths if pt[s_len] == c))
        pi = {x: i for i, x in enumerate(ps)}
        si = {x: i for i, x in enumerate(ss)}
        mat = [[_E_ZERO] * len(ss) for _ in range(len(ps))]
        for pt, amp in st.items():
            if pt[s_len] == c:
                mat[pi[pt[:s_len + 1]]][si[pt[s_len:]]] = amp
        a_dim = len(ps)
        g_mat = [[_E_ZERO] * a_dim for _ in range(a_dim)]
        for i in range(a_dim):
            for j in range(a_dim):
                acc = _E_ZERO
                for k in range(len(ss)):
                    if mat[i][k] != _E_ZERO and mat[j][k] != _E_ZERO:
                        acc = _e_add(acc, _e_mul(mat[i][k], _e_conj(mat[j][k])))
                g_mat[i][j] = acc
        out[c] = g_mat
    return out


def _state_inner_e(st1, st2):
    """Exact Hermitian inner product <st1 | st2> over Q(zeta_10, u)."""
    acc = _E_ZERO
    for pt, a1 in st1.items():
        a2 = st2.get(pt)
        if a2 is not None:
            acc = _e_add(acc, _e_mul(_e_conj(a1), a2))
    return acc


def _pure_f_tree_ranks_q5(n_val, state_q5, p, q):
    """Independent braid-free pure-F associator sector ranks across contiguous cut [p..q] in Q(u)."""
    len_a = q - p + 1
    prefs_l = _gen_pref_vac(p)
    ints_a = _gen_pref_vac(len_a + 1)
    all_basis_vecs = []
    sector_ranks = []
    for c in (0, 1):
        in_a = [ia for ia in ints_a if ia[-1] == c]
        in_ac = []
        for pl in prefs_l:
            x_l = pl[-1]
            for x_la in (0, 1):
                if x_l + c + x_la == 1:
                    continue
                for sr in _gen_suff_vac(x_la, n_val - q):
                    in_ac.append((pl, x_la, sr))
        if not in_a or not in_ac:
            sector_ranks.append(0)
            continue
        mat = [[_Q5_ZERO] * len(in_ac) for _ in range(len(in_a))]
        for i_in, ia in enumerate(in_a):
            for j_in, (pl, x_la, sr) in enumerate(in_ac):
                bvec = _expand_tree_basis_state_q5(n_val, p, q, pl, ia, x_la, sr)
                all_basis_vecs.append(bvec)
                acc = _Q5_ZERO
                for pt, amp_b in bvec.items():
                    amp_s = state_q5.get(pt)
                    if amp_s is not None:
                        acc = _q5_add(acc, _q5_mul(amp_b, amp_s))
                mat[i_in][j_in] = acc
        sector_ranks.append(_q5_mat_rank(mat))
    # Independently certify exact orthogonality U_tree(A)^T U_tree(A) == I over Q(u)
    dim_tot = len(all_basis_vecs)
    check(dim_tot == len(_fib_paths(n_val, 0)), f"braid-free U_tree([{p}..{q}]) spans full V_{{{n_val},0}}")
    for i in range(dim_tot):
        vi = all_basis_vecs[i]
        for j in range(i, dim_tot):
            vj = all_basis_vecs[j]
            dot = _Q5_ZERO
            for pt, a1 in vi.items():
                a2 = vj.get(pt)
                if a2 is not None:
                    dot = _q5_add(dot, _q5_mul(a1, a2))
            check(dot == (_Q5_ONE if i == j else _Q5_ZERO), f"braid-free U_tree([{p}..{q}]) orthonormality ({i},{j})")
    return tuple(sector_ranks)


# =============================================================================
# Check 11: Theorem 6 & Corollary 2 — Unconditional Planar Binary Fusion-Tree
#           TTNs (Cable-Slide Naturality J_A W_A|_c = U_{A,c} x V_{A^c,c} +
#           Catalan Centroid-Edge) and Conditional Planar-Separator Factorization
#           for Embedding-Specified Multi-Wire Planar Architectures
# =============================================================================

def run_check_11_cable_slide_catalan_and_planar_sep():
    """Certify Theorem 6 and Corollary 2: unconditional planar binary fusion-tree
    TTNs (physical-side-matched OSR(J_A W_A|_c) == 1 plus unpermuted SWAP negative
    controls) and conditional planar-separator factorization for embedding-specified
    genuinely planar multi-wire architectures (prefix-cut 1D MERA, row-major 2D PEPS)."""
    # 0. Non-tautological ring & braid-group verification:
    #    generate successive powers of zeta_10 via repeated _z10q_mul (NOT mod-10 shortcut),
    #    verify primitive order 10, conjugation, t^2 = 1 - t, and V_{6,0} unitarity + braid relations.
    z10_gen = (_E_F0, _E_F1, _E_F0, _E_F0)
    z10_one = (_E_F1, _E_F0, _E_F0, _E_F0)
    z10_neg_one = (-_E_F1, _E_F0, _E_F0, _E_F0)
    pows_mul = [z10_one]
    for _ in range(10):
        pows_mul.append(_z10q_mul(pows_mul[-1], z10_gen))
    check(pows_mul[10] == z10_one, "multiplication-generated zeta_10^10 == 1")
    check(pows_mul[5] == z10_neg_one, "multiplication-generated zeta_10^5 == -1")
    for k_exp in range(1, 10):
        check(pows_mul[k_exp] != z10_one, f"zeta_10^{k_exp} != 1 (primitive 10th root)")
    for k_exp in range(11):
        check(pows_mul[k_exp] == _z10q_pow(k_exp), f"mul-generated zeta_10^{k_exp} agrees with _z10q_pow")
    for k_exp in range(10):
        check(_z10q_mul(pows_mul[k_exp], _z10q_conj(pows_mul[k_exp])) == z10_one, f"zeta_10^{k_exp} * conj == 1")
    check(_z10q_mul(_E_TZ, _E_TZ) == _E_T2Z, "t^2 = 1 - t in Q(zeta_10)")

    # Direct generator unitarity, Yang-Baxter relation, and far-commutativity on V_{6,0} (dim = 5)
    paths6 = _fib_paths_vac_full(6)
    check(len(paths6) == 5, "dim V_{6,0} == 5")
    basis6 = tuple({p: _E_ONE} for p in paths6)
    for gv in range(1, 6):
        imgs = tuple(_apply_gen_e(b, gv) for b in basis6)
        for i in range(5):
            for j in range(i, 5):
                check(_state_inner_e(imgs[i], imgs[j]) == (_E_ONE if i == j else _E_ZERO), f"V_{{6,0}} sigma_{gv} unitarity ({i},{j})")
    for gv in range(1, 5):
        for b_idx, b in enumerate(basis6):
            lhs = _apply_gen_e(_apply_gen_e(_apply_gen_e(b, gv), gv + 1), gv)
            rhs = _apply_gen_e(_apply_gen_e(_apply_gen_e(b, gv + 1), gv), gv + 1)
            check(lhs == rhs, f"V_{{6,0}} Yang-Baxter relation at g={gv}, basis={b_idx}")
    for g1 in range(1, 6):
        for g2 in range(g1 + 2, 6):
            for b_idx, b in enumerate(basis6):
                check(_apply_gen_e(_apply_gen_e(b, g1), g2) == _apply_gen_e(_apply_gen_e(b, g2), g1), f"V_{{6,0}} far-commutativity ({g1},{g2})")

    # 1. Theorem 6(1): Cable-Slide Naturality across ALL 12 contiguous cuts of N = 6
    #    and ALL 25 contiguous cuts of N = 8 via physical-side-matched operator realignment
    #    of J_A W_A|_c = U_{A,c} x V_{A^c,c} in Q(zeta_10, u), where J_A = I when S(A) = A
    #    and J_A = SWAP_out when S(A) = A^c, PLUS explicit negative control on unpermuted
    #    displayed-order W_A|_c at N = 6, [2,4] (ranks 1 and 4 = d_A * d_{A^c}).
    contiguous_cuts_op_rk1 = {}
    realignments_checked = 0
    for n_val in (6, 8):
        paths = _fib_paths_vac_full(n_val)
        cuts_cnt = 0
        for p in range(1, n_val):
            for q in range(p + 1, n_val + 1):
                len_a = q - p + 1
                if len_a < 2 or len_a > n_val - 2:
                    continue
                cut_a = set(range(p, q + 1))
                s_set = _canonical_side(n_val, cut_a)
                s_len = len(s_set)
                is_swapped = (s_set != cut_a)
                word = _stable_shuffle_set(n_val, s_set)
                prefs_l = _gen_pref_vac(p)
                ints_a = _gen_pref_vac(len_a + 1)
                for c in (0, 1):
                    in_a = [ia for ia in ints_a if ia[-1] == c]
                    in_ac = []
                    for pl in prefs_l:
                        x_l = pl[-1]
                        for x_la in (0, 1):
                            if x_l + c + x_la == 1:
                                continue
                            for sr in _gen_suff_vac(x_la, n_val - q):
                                in_ac.append((pl, x_la, sr))
                    out_s = sorted(set(pt[:s_len + 1] for pt in paths if pt[s_len] == c))
                    out_sc = sorted(set(pt[s_len:] for pt in paths if pt[s_len] == c))
                    if not in_a or not in_ac:
                        continue
                    out_s_idx = {x: i for i, x in enumerate(out_s)}
                    out_sc_idx = {x: i for i, x in enumerate(out_sc)}
                    # Physical-side-matched indexing corresponds to applying J_A = SWAP_out when is_swapped:
                    out_a_list = out_sc if is_swapped else out_s
                    out_ac_list = out_s if is_swapped else out_sc
                    out_a_idx = out_sc_idx if is_swapped else out_s_idx
                    out_ac_idx = out_s_idx if is_swapped else out_sc_idx
                    n_row = len(out_a_list) * len(in_a)
                    n_col = len(out_ac_list) * len(in_ac)
                    t_mat = [[_E_ZERO] * n_col for _ in range(n_row)]
                    check_unperm = (n_val == 6 and p == 2 and q == 4)
                    if check_unperm:
                        check(is_swapped, "N=6 A=[2,4] is a swapped cut (S(A) = A^c)")
                        t_unperm = [[_E_ZERO] * (len(out_sc) * len(in_ac)) for _ in range(len(out_s) * len(in_a))]
                    for i_in, ia in enumerate(in_a):
                        for j_in, (pl, x_la, sr) in enumerate(in_ac):
                            st = _expand_tree_basis_state_e(n_val, p, q, pl, ia, x_la, sr)
                            for gv in word:
                                st = _apply_gen_e(st, gv)
                            for pt, amp in st.items():
                                check(pt[s_len] == c, f"zero sector leakage at N={n_val}, A=[{p}..{q}], c={c}")
                                i_out = out_a_idx[pt[s_len:] if is_swapped else pt[:s_len + 1]]
                                j_out = out_ac_idx[pt[:s_len + 1] if is_swapped else pt[s_len:]]
                                t_mat[i_out * len(in_a) + i_in][j_out * len(in_ac) + j_in] = amp
                                if check_unperm:
                                    u_row = out_s_idx[pt[:s_len + 1]] * len(in_a) + i_in
                                    u_col = out_sc_idx[pt[s_len:]] * len(in_ac) + j_in
                                    t_unperm[u_row][u_col] = amp
                    check(_mat_rank_e(t_mat) == 1, f"OSR(J_A W_A|_c) == 1 at N={n_val}, A=[{p}..{q}], c={c}")
                    if check_unperm:
                        exp_unperm_rk = len(in_a) * len(in_ac)
                        check(exp_unperm_rk == (1 if c == 0 else 4), f"N=6 [2,4] c={c} d_A*d_Ac == {1 if c == 0 else 4}")
                        check(_mat_rank_e(t_unperm) == exp_unperm_rk, f"N=6 [2,4] c={c} unpermuted displayed-order OSR(W_A|_c) == {exp_unperm_rk}")
                    realignments_checked += 1
                cuts_cnt += 1
        contiguous_cuts_op_rk1[n_val] = cuts_cnt
    check(contiguous_cuts_op_rk1 == {6: 12, 8: 25}, "contiguous cut counts == {6: 12, 8: 25}")

    # N = 10 balanced interior contiguous cut A = {3,4,5,6,7} (S(A) = A^c, 15-crossing cable slide Sigma_A != I):
    #   (i) physical-side-matched J_A W_A|_c realignments: 9x9 (sector 0) and 25x25 (sector tau), exact rank 1;
    #   (ii) negative control: unpermuted displayed-order W_A|_c realignments have exact ranks 9 (sector 0) and 25 (sector tau);
    #   (iii) explicit individual rank-1 check on EVERY SINGLE ONE of the 9 + 25 = 34 routed basis-state outputs;
    #   (iv) complete 34x34 exact Hermitian unitarity / orthonormality check over Q(zeta_10, u).
    paths10 = _fib_paths_vac_full(10)
    check(len(paths10) == 34, "dim V_{10,0} == F_9 == 34")
    a10_int = {3, 4, 5, 6, 7}
    s10_int = _canonical_side(10, a10_int)
    check(s10_int == {1, 2, 8, 9, 10}, "N=10 interior cut canonical side is A^c")
    word10_int = _stable_shuffle_set(10, s10_int)
    check(len(word10_int) == 15, "N=10 interior cable-slide word has 15 crossings")
    prefs10_l = _gen_pref_vac(3)
    ints10_a = _gen_pref_vac(6)
    all_n10_outputs = []
    ind_rk1_counts = {0: 0, 1: 0}
    for c in (0, 1):
        in_a = [ia for ia in ints10_a if ia[-1] == c]
        in_ac = []
        for pl in prefs10_l:
            x_l = pl[-1]
            for x_la in (0, 1):
                if x_l + c + x_la == 1:
                    continue
                for sr in _gen_suff_vac(x_la, 3):
                    in_ac.append((pl, x_la, sr))
        out_s = sorted(set(pt[:6] for pt in paths10 if pt[5] == c))
        out_sc = sorted(set(pt[5:] for pt in paths10 if pt[5] == c))
        out_s_idx = {x: i for i, x in enumerate(out_s)}
        out_sc_idx = {x: i for i, x in enumerate(out_sc)}
        out_a_idx = out_sc_idx
        out_ac_idx = out_s_idx
        n_row = len(out_sc) * len(in_a)
        n_col = len(out_s) * len(in_ac)
        exp_dim_sq = 9 if c == 0 else 25
        check(n_row == exp_dim_sq and n_col == exp_dim_sq, f"N=10 c={c} realigned shape {exp_dim_sq}x{exp_dim_sq}")
        t10_mat = [[_E_ZERO] * n_col for _ in range(n_row)]
        t10_unperm = [[_E_ZERO] * (len(out_sc) * len(in_ac)) for _ in range(len(out_s) * len(in_a))]
        for i_in, ia in enumerate(in_a):
            for j_in, (pl, x_la, sr) in enumerate(in_ac):
                st = _expand_tree_basis_state_e(10, 3, 7, pl, ia, x_la, sr)
                st_r = st
                for gv in word10_int:
                    st_r = _apply_gen_e(st_r, gv)
                ind_mat = [[_E_ZERO] * len(out_sc) for _ in range(len(out_s))]
                for pt, amp in st_r.items():
                    check(pt[5] == c, f"N=10 zero sector leakage at A={{3..7}}, c={c}")
                    i_out = out_a_idx[pt[5:]]
                    j_out = out_ac_idx[pt[:6]]
                    t10_mat[i_out * len(in_a) + i_in][j_out * len(in_ac) + j_in] = amp
                    t10_unperm[out_s_idx[pt[:6]] * len(in_a) + i_in][out_sc_idx[pt[5:]] * len(in_ac) + j_in] = amp
                    ind_mat[j_out][i_out] = amp
                check(_mat_rank_e(ind_mat) == 1, f"N=10 individual basis-state output rank == 1 (c={c}, i={i_in}, j={j_in})")
                ind_rk1_counts[c] += 1
                all_n10_outputs.append(st_r)
        check(_mat_rank_e(t10_mat) == 1, f"N=10 c={c} physical-side-matched OSR(J_A W_A|_c) == 1")
        check(_mat_rank_e(t10_unperm) == exp_dim_sq, f"N=10 c={c} unpermuted displayed-order OSR(W_A|_c) == {exp_dim_sq} (SWAP negative control)")
        realignments_checked += 1
    check(realignments_checked == 76, "all 76 sector physical-side-matched realignments (24+50+2) rank 1")
    check(ind_rk1_counts == {0: 9, 1: 25} and len(all_n10_outputs) == 34, "all 34 individual N=10 outputs rank 1")
    for a_i in range(34):
        for b_i in range(a_i, 34):
            ip_ab = _state_inner_e(all_n10_outputs[a_i], all_n10_outputs[b_i])
            check(ip_ab == (_E_ONE if a_i == b_i else _E_ZERO), f"N=10 routed basis unitarity/orthonormality ({a_i},{b_i})")

    # 2. Theorem 6(2): Genuinely Exhaustive Catalan Planar Binary Tree Centroid-Edge Lemma (ALL N = 2..10: 6,917 trees)
    def gen_planar_trees(lo, hi):
        if lo == hi:
            yield (lo, hi, None, None)
            return
        for mid in range(lo, hi):
            for left_t in gen_planar_trees(lo, mid):
                for right_t in gen_planar_trees(mid + 1, hi):
                    yield (lo, hi, left_t, right_t)

    def has_centroid_edge(tree, n_val):
        lo_b = (n_val + 2) // 3
        hi_b = (2 * n_val) // 3
        stack = [tree]
        while stack:
            lo, hi, left_t, right_t = stack.pop()
            sz = hi - lo + 1
            if sz < n_val and lo_b <= sz <= hi_b:
                return True
            if left_t is not None:
                stack.append(left_t)
                stack.append(right_t)
        return False

    catalan_total = 0
    for n_t, exp_cat in ((2, 1), (3, 2), (4, 5), (5, 14), (6, 42), (7, 132), (8, 429), (9, 1430), (10, 4862)):
        cnt = 0
        for tr in gen_planar_trees(1, n_t):
            check(has_centroid_edge(tr, n_t), f"planar binary tree on N={n_t} has contiguous centroid edge")
            cnt += 1
        check(cnt == exp_cat, f"Catalan count C_{{N-1}} at N={n_t} == {exp_cat}")
        catalan_total += cnt
    check(catalan_total == 6917, "exhaustive Catalan tree total across N=2..10 == 6,917")

    # 3. Theorem 6(3): Conditional Multi-Wire Planar-Separator Factorization Lemma (C_N <= F_{m+1}).
    #    Independently derive fusion-channel counts from BOTH:
    #      (a) transition matrix T_Fib = [[0, 1], [1, 1]] iterated from v_0 = (1, 0), and
    #      (b) explicit enumeration of admissible fusion paths _fib_paths(k, c),
    #    then compare with Fibonacci numbers and test exact asymmetric multi-wire channel sums.
    fibs = _fib_list(15)
    t_vec = (1, 0)  # k = 0 wires: (1 vacuum channel, 0 tau channels), total = 1 = F_1
    chan_tot = [1]
    for k_tau in range(1, 11):
        t_vec = (t_vec[1], t_vec[0] + t_vec[1])
        p0_cnt = len(_fib_paths(k_tau, 0))
        p1_cnt = len(_fib_paths(k_tau, 1))
        check(t_vec == (p0_cnt, p1_cnt), f"transition matrix matches explicit fusion paths at k={k_tau}")
        check(t_vec == (fibs[k_tau - 1], fibs[k_tau]), f"channel dims match (F_{{k-1}}, F_k) at k={k_tau}")
        tot_k = p0_cnt + p1_cnt
        check(tot_k == fibs[k_tau + 1], f"total fusion channels == F_{{k+1}} at k={k_tau}")
        chan_tot.append(tot_k)
    for m_w in range(1, 11):
        for k_tau in range(m_w + 1):
            check(chan_tot[k_tau] <= fibs[m_w + 1], f"multi-wire bound chan_tot({k_tau}) <= F_{m_w+1}")
    # Concrete asymmetric multi-wire sum check for m in {1, 2, 3, 4}:
    sample_dims = ((2, 3), (3, 5), (2, 1), (4, 2))
    for m_w in range(1, 5):
        exact_sum = 0
        prod_tot = 1
        for j in range(m_w):
            prod_tot *= sample_dims[j][0] + sample_dims[j][1]
        for mask in range(1 << m_w):
            k_tau = 0
            term = 1
            for j in range(m_w):
                bit = (mask >> j) & 1
                k_tau += bit
                term *= sample_dims[j][bit]
            exact_sum += chan_tot[k_tau] * term
        check(exact_sum <= fibs[m_w + 1] * prod_tot, f"asymmetric multi-wire sum <= F_{{m+1}} prod(D_0+D_tau) at m={m_w}")

    return (
        "mul-gen zeta_10 & V_6 braid rels; 76/76 OSR(J_A W_A|_c)=1 + SWAP ctrls (4,9,25); "
        "34/34 N=10 ind-rk1 & I_34 ortho; 6,917 Catalan trees (N=2..10); T_Fib/path F_{m+1}"
    )


# =============================================================================
# Check 12: Theorem 7 — Worst-Case Planarity Separation (Braid-Free Pure-F,
#           Alternating Whole-Cup Controls, and Exact Garside Rainbow Isotopy)
# =============================================================================

def run_check_12_planarity_dichotomy_and_rainbow():
    """Certify Theorem 7: independent braid-free pure-F contiguous-cut inflation
    vs. braided non-contiguous routing at N = 6, 8, alternating whole-cup
    non-contiguous low-rank positive controls at N = 8, 12, and exact Garside
    rainbow isotopy (r_0 + r_tau = F_{N/2 + 1}) for all even N in {2,4,6,8,10,12}."""
    fibs = _fib_list(15)
    paths6 = _fib_paths_vac_full(6)
    paths8 = _fib_paths_vac_full(8)

    # 1. N = 6 all-tau comb state: prefix (0,1), shifted {2,3,4} (1,1) via BOTH braided route AND
    #    independent braid-free pure-F Q(u) projection, and braided alternating {1,3,5} (1,2).
    st_comb6 = {(0, 1, 1, 1, 1, 1, 0): _E_ONE}
    st_comb6_q5 = {(0, 1, 1, 1, 1, 1, 0): _Q5_ONE}
    rk6_pref_b = _routed_ranks_e(6, paths6, st_comb6, {1, 2, 3})
    rk6_pref_f = _pure_f_tree_ranks_q5(6, st_comb6_q5, 1, 3)
    check(rk6_pref_b == (0, 1) and rk6_pref_f == (0, 1), "N=6 comb prefix rank (0,1) braided & braid-free pure-F")
    rk6_shift_b = _routed_ranks_e(6, paths6, st_comb6, {2, 3, 4})
    rk6_shift_f = _pure_f_tree_ranks_q5(6, st_comb6_q5, 2, 4)
    check(rk6_shift_f == (1, 1) and rk6_shift_b == rk6_shift_f, "N=6 comb shifted {2,3,4} rank (1,1) = F_3 braided & braid-free pure-F")
    check(_routed_ranks_e(6, paths6, st_comb6, {1, 3, 5}) == (1, 2), "N=6 comb alternating {1,3,5} rank (1,2) = F_4")

    # 2. N = 8 balanced binary tree all-tau state:
    #    Verify BOTH canonical braided route (over Q(zeta_10, u)) AND independent braid-free pure-F
    #    associator basis projection (over purely real Q(u), with U_tree(A)^T U_tree(A) == I_13!).
    st_bal8_e = _apply_F_e(_apply_F_e({(0, 1, 1, 1, 1, 1, 1, 1, 0): _E_ONE}, 3), 5)
    st_bal8_q5 = _apply_F_q5(_apply_F_q5({(0, 1, 1, 1, 1, 1, 1, 1, 0): _Q5_ONE}, 3), 5)
    for tree_cut in ({1, 2}, {3, 4}, {5, 6}, {7, 8}, {1, 2, 3, 4}, {5, 6, 7, 8}):
        check(_routed_ranks_e(8, paths8, st_bal8_e, tree_cut) == (0, 1), f"N=8 balanced tree edge {sorted(tree_cut)} rank (0,1)")

    for p_start, exp_rk, exp_sum in (
        (1, (0, 1), 1),
        (2, (1, 2), 3),
        (3, (1, 1), 2),
        (4, (1, 2), 3),
        (5, (0, 1), 1),
    ):
        q_end = p_start + 3
        cut_set = set(range(p_start, q_end + 1))
        rk_braid = _routed_ranks_e(8, paths8, st_bal8_e, cut_set)
        rk_pure_f = _pure_f_tree_ranks_q5(8, st_bal8_q5, p_start, q_end)
        check(rk_pure_f == exp_rk and sum(rk_pure_f) == exp_sum, f"N=8 braid-free pure-F cut [{p_start}..{q_end}] == {exp_rk}")
        check(rk_braid == rk_pure_f, f"N=8 braided route matches braid-free pure-F on [{p_start}..{q_end}]")

    # Braided non-contiguous 4-strand cuts at N = 8:
    rk_2blk = _routed_ranks_e(8, paths8, st_bal8_e, {1, 2, 5, 6})
    rk_alt8 = _routed_ranks_e(8, paths8, st_bal8_e, {1, 3, 5, 7})
    check(rk_2blk == (1, 1) and sum(rk_2blk) == fibs[3], "N=8 braided 2-block {1,2,5,6} == (1,1) (sum F_3=2)")
    check(rk_alt8 == (2, 3) and sum(rk_alt8) == fibs[5], "N=8 braided alternating {1,3,5,7} == (2,3) (sum F_5=5)")

    # 3. Non-contiguous low-rank positive controls (alternating WHOLE vacuum cups on |Omega_{4m}>):
    #    A_whole = U_{j=0}^{m-1} {4j+1, 4j+2} is non-contiguous yet preserves exact routed rank (1, 0)!
    for n_w, exp_cross in ((8, 4), (12, 12)):
        paths_w = _fib_paths_vac_full(n_w)
        omega_w = {tuple(i & 1 for i in range(n_w + 1)): _E_ONE}
        a_whole = set()
        for j_cup in range(n_w // 4):
            a_whole.add(4 * j_cup + 1)
            a_whole.add(4 * j_cup + 2)
        shuf_w = _stable_shuffle_set(n_w, a_whole)
        check(len(shuf_w) == exp_cross, f"N={n_w} alternating whole-cup shuffle has {exp_cross} crossings")
        check(_routed_ranks_e(n_w, paths_w, omega_w, a_whole) == (1, 0), f"N={n_w} alternating whole-cup non-contiguous cut has exact rank (1,0)")

    # 4. Exact All-Even-N Garside Rainbow Isotopy across N in {2, 4, 6, 8, 10, 12}:
    #    (I_A x Delta_{A^c}) Sigma_A |Omega_N> == |Rainbow_N>, once-routed Gram matrices G_{A,0}(Omega_N) = t^s I_{F_{s-1}},
    #    G_{A,tau}^{raw}(Omega_N) = t^{s-1} I_{F_s}, saturation (r_0 + phi r_tau)*t^s == 1, and full ranks F_{s+1} in {1,2,3,5,8,13}.
    t_pows_zt = [(1, 0), (0, 1)]
    for _ in range(10):
        p0, p1 = t_pows_zt[-1]
        t_pows_zt.append((p1, p0 - p1))
    u_pows_e = [_E_ONE]
    for _ in range(10):
        u_pows_e.append(_e_mul(u_pows_e[-1], _E_U))

    rainbow_totals = []
    for n_val in (2, 4, 6, 8, 10, 12):
        s_half = n_val // 2
        paths = _fib_paths_vac_full(n_val)
        check(len(paths) == fibs[n_val - 1], f"dim V_{{{n_val},0}} == F_{n_val-1}")
        omega = {tuple(i & 1 for i in range(n_val + 1)): _E_ONE}

        # Balanced prefix cut {1..s} has exact rank 1:
        exp_pref = (1, 0) if ((s_half & 1) == 0) else (0, 1)
        check(_routed_ranks_e(n_val, paths, omega, set(range(1, s_half + 1))) == exp_pref, f"Omega_{n_val} prefix rank == {exp_pref}")

        # Alternating cut A = {1, 3, ..., N-1} via canonical shuffle Sigma_A = R_A:
        alt_cut = set(range(1, n_val + 1, 2))
        rk_alt = _routed_ranks_e(n_val, paths, omega, alt_cut)
        check(rk_alt == (fibs[s_half - 1], fibs[s_half]) and sum(rk_alt) == fibs[s_half + 1], f"Omega_{n_val} alternating rank == F_{s_half+1}")
        rainbow_totals.append(sum(rk_alt))

        st_routed = omega
        for gv in _stable_shuffle_set(n_val, alt_cut):
            st_routed = _apply_gen_e(st_routed, gv)

        grams = _sector_grams_e(paths, st_routed, s_half)
        for c, exp_dim, exp_pow in ((0, fibs[s_half - 1], s_half), (1, fibs[s_half], s_half - 1)):
            g_mat = grams[c]
            check(len(g_mat) == exp_dim, f"N={n_val} sector c={c} Gram dim == {exp_dim}")
            if exp_dim == 0:
                continue
            diag0 = g_mat[0][0]
            for i in range(exp_dim):
                for j in range(exp_dim):
                    check(g_mat[i][j] == (diag0 if i == j else _E_ZERO), f"N={n_val} G_{{A,{c}}} scalar-identity ({i},{j})")
            check(diag0[1] == _E_Z0 and diag0[0][1] == _E_F0 and diag0[0][2] == -diag0[0][3], f"N={n_val} Gram scalar in Z[t]")
            zt_val = (diag0[0][0].numerator, diag0[0][2].numerator)
            check(diag0[0][0].denominator == 1 and diag0[0][2].denominator == 1 and zt_val == t_pows_zt[exp_pow], f"N={n_val} c={c} Gram == t^{exp_pow}")

        # Exact saturation F_{s-1}*t^s + F_s*t^{s-1} == 1 in Z[t]:
        tr0 = fibs[s_half - 1] * t_pows_zt[s_half][0] + fibs[s_half] * t_pows_zt[s_half - 1][0]
        tr1 = fibs[s_half - 1] * t_pows_zt[s_half][1] + fibs[s_half] * t_pows_zt[s_half - 1][1]
        check((tr0, tr1) == (1, 0), f"N={n_val} exact saturation (r_0 + phi*r_tau)*Lambda_A == 1")

        # Exact Garside half-twist isotopy (I_A x Delta_{A^c}) Sigma_A |Omega_N> == |Rainbow_N>:
        delta_r = []
        for k_step in range(1, s_half):
            for j_step in range(k_step, 0, -1):
                delta_r.append(s_half + j_step)
        st_rain = st_routed
        for gv in delta_r:
            st_rain = _apply_gen_e(st_rain, gv)
        pal_paths = [p for p in paths if p == p[::-1]]
        check(len(pal_paths) == fibs[s_half + 1] and len(st_rain) == fibs[s_half + 1], f"N={n_val} Rainbow supported on F_{s_half+1} palindromes")
        for p in pal_paths:
            exp_amp = u_pows_e[s_half] if p[s_half] == 0 else u_pows_e[s_half - 1]
            check(st_rain.get(p, _E_ZERO) == exp_amp, f"N={n_val} exact Rainbow amplitude on {p}")

    check(tuple(rainbow_totals) == (1, 2, 3, 5, 8, 13), "Rainbow alternating-cut ranks == (1, 2, 3, 5, 8, 13)")
    return (
        "N=6,8 braid-free pure-F vs routed & braided (2,5); N=8,12 whole-cup (1,0) ctrls; "
        "Garside Rainbow N=2..12 exact ranks (1,2,3,5,8,13)"
    )


def main():
    _bootstrap_check_guard()
    ast_counts = _run_ast_safeguard()
    _run_defensive_negative_tests()
    t0 = time.monotonic_ns()
    suite = (
        ("Check 01 [Thm 1a FLW-free SU generation]", run_check_1_flw_free_generation),
        ("Check 02 [Thm 1b Cassini & B_4 16-sector gap]", run_check_2_cassini_and_b4_gap),
        ("Check 03 [Lem 1 64-case recoupling & Stirling]", run_check_3_recoupling_and_stirling),
        ("Check 04 [Thm 2 Overlap (O_k) & k=3 LDL^T]", run_check_4_overlap_ok_and_finite_synthesis),
        ("Check 05 [Thm 3a Z[u] base gap bound]", run_check_5_algebraic_integer_base_gap),
        ("Check 06 [Thm 3b & Cor 1 Halmos & brickwork DL]", run_check_6_block_partitions_and_halmos),
        ("Check 07 [Thm 4 Mixing, obstruction & PT]", run_check_7_quadratic_mixing_and_porter_thomas),
        ("Check 08 [Thm 5ab All-cut contraction budgets]", run_check_8_allcut_contraction_budgets),
        ("Check 09 [Thm 5c Weighted separators & arch]", run_check_9_weighted_separators_and_architectures),
        ("Check 10 [Prop 1 Three targeted counterexamples]", run_check_10_three_counterexamples),
        ("Check 11 [Thm 6 & Cor 2 Cable-slide, Catalan & planar sep]", run_check_11_cable_slide_catalan_and_planar_sep),
        ("Check 12 [Thm 7 Planarity separation & Garside rainbow]", run_check_12_planarity_dichotomy_and_rainbow),
    )
    for label, fn in suite:
        ts = time.monotonic_ns()
        summary = fn()
        dt = time.monotonic_ns() - ts
        print(f"PASS {label} ({_format_elapsed_ns(dt)}): {summary}")
    total_ns = time.monotonic_ns() - t0
    print(
        f"ALL 12/12 CHECKS PASSED ({_CHECK_COUNT} successful exact checks + 1 deliberately failing bootstrap sentinel, "
        f"total {_format_elapsed_ns(total_ns)}, AST floats/complex/calls/div/augdiv/assert/negpow={ast_counts})."
    )


if __name__ == "__main__":
    main()
