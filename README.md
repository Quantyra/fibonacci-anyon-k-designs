# Constant-Gap Fibonacci Anyon Unitary $k$-Designs in Quadratic Depth Without Projective-Density Imports and All-Cut Tensor-Network Obstructions

**Author:** Daniel Fredriksen (Quantyra Inc., ORCID [0009-0002-9123-7435](https://orcid.org/0009-0002-9123-7435)) · [Manuscript](manuscript.pdf) · [LaTeX source](manuscript.tex) · [Prospective Lean plan](lean-certification-plan.md)

## Summary

This standalone preprint package constructs approximate unitary $k$-designs on the non-tensor-product $N$-strand Fibonacci anyon fusion space $\mathcal{H}_N = V_{N,0} \oplus V_{N,\tau}$ ($\dim V_{N,0} = F_{N-1}$, $\dim V_{N,\tau} = F_N$) with a uniform constant physical spectral gap $\Omega_k(1)$, sharp quadratic sequential braid length $\Theta_{k,c}(N^2)$, fixed-order Porter--Thomas anti-concentration, and simultaneous all-$(2^N-2)$-cut exponential entanglement contraction forcing sector-weighted tensor-network lower bounds:

1. **Elementary FLW-free Lie closure and exact Cassini resonance threshold (Theorem 1):** Proves unconditionally—without importing Freedman--Larsen--Wang (2002)—that the squared-braid subgroup $\Gamma_M = \langle \sigma_1^2, \dots, \sigma_{M-1}^2 \rangle \le B_M$ satisfies $\overline{\rho(\Gamma_M)}^\circ = \mathrm{SU}(F_{M-1}) \times \mathrm{SU}(F_M)$ for every $M \ge 4$ via a $B_3$ Galois-conjugate trace argument, an $8$-dimensional real $\mathfrak{su}(3)$ Lie closure on $V_{4,\tau}$, and an inductive $M \ge 5$ single-unit block double commutator. Proves the exact phase-resonance threshold $\ker H_M^{(k)} = \operatorname{im} P_M^{(k)} \iff k < 5 F_{M-1} F_M$ ($30$ on $B_4$, $75 > 64$ on $B_5$), certified alongside an exact $16$-sector $\mathbb{Q}(u)$ $LDL^\top$ gap enclosure $\frac{1259}{10000} < \operatorname{gap}(H_4^{(2)}) < \frac{1260}{10000}$.
2. **Factorial-free general-$k$ overlapping-interval bound $(O_k)$ (Lemma 1 and Theorem 2):** Establishes a $64$-case weighted recoupling identity in $\mathbb{Z}[u]/(u^4+u^2-1)$ and Weierstrass--Gershgorin permutation Gram bounds, then constructs a formal orthogonal-label synthesis map $T$ ($T^\dagger T = G_A \otimes G_B \otimes G_C$) and exact isometries $E_{AB}, E_{BC}$ with zero permutation mismatch to prove $\|P_{AB}^{(k)} P_{BC}^{(k)} - P_{ABC}^{(k)}\|_{\mathrm{op}} < 10^{-3}$ for all $k \ge 2$ and $|A|,|B|,|C| \ge m_0(k) = \min\{m \ge 6 : F_{m-1} \ge 2^{12} k^2\} = O(\log k)$ ($m_0(64) = 38$), stress-tested at $k=3$ on $(6,6,6)$ via exact $72\times 72$ ($\mathbb{Q}(u)$) and $144\times 144$ ($\mathbb{Q}$) $LDL^\top$ certificates.
3. **Explicit algebraic-integer base gap and uniform constant spectral gap $\Omega_k(1)$ (Theorem 3):** Uses exact $\mathbb{Z}[u]$ integrality of $H_M^{(k)}$, the exact non-real Galois-embedding Frobenius norm $\|\sigma_\pm(F)\|_F^2 = 2\phi^3 < 9 < 16$, and embedding invariance of matrix rank (no $\binom{d}{r}$ factor) to derive the explicit unconditional base gap $\Delta_*(k) \ge B_*^{-4 d_*}$ (honestly noting that $B_*^{-4 d_*}$ is astronomically conservative), and lifts it via overlapping block-pair partitions and Halmos's two-subspace anticommutator bound ($K^2 \succeq \frac{499}{500} K$) to $\operatorname{gap}(H_N^{(k)}) \ge \frac{499}{1000}\Delta_*(k) = \Omega_k(1)$ for every $N \ge m_0(k)$.
4. **Sharp $\Theta_{k,c}(N^2)$ sequential mixing and Porter--Thomas anti-concentration (Theorem 4):** Collapses recursive-bisection $O_k(N^8)$ sequential mixing by six powers of $N$ to exact $\Theta_{k,c}(N^2)$ sequential braid length for error $e^{-cN}$ (with matching traceless two-strand lower bound), certifying fixed-order Porter--Thomas moments ($1 \le j \le 64$) to error $D^j e^{-64N} = e^{-\Omega(N)}$ and Paley--Zygmund anti-concentration $\Pr[Z \ge 1/2] \ge 1/8 - o(1)$ on $V_{N,0}$.
5. **All-$2^N$-cut exponential contraction, restored sector-weighted tensor-network obstructions, and three sharp counterexamples (Theorem 5 and Proposition 1):** Transfers both large-cut ($64$-th moment) and small-cut (centered Frobenius variance) bounds from exact Haar moments to the $e^{-64N}$-approximate $64$-design to certify $\Lambda_A(W_N\ket{\Omega_N}) < (9/10)^{\min(|A|,N-|A|)}$ simultaneously across all $2^N - 2$ nontrivial cuts in length $\Theta(N^2)$, proving restored $\phi C$-weighted separator lower bounds of $2^{\Omega(N)}$ (MPS, bounded-degree TTN), $2^{\Omega(N/\log N)}$ (1D MERA), $2^{\Omega(\sqrt{N})}$ (2D PEPS), and $2^{\Omega(N^{1/d})}$ ($d$-grids), paired explicitly with three sharp counterexamples: (a) joint split-cup compression failure ($t^2 \neq t^4$ on $B_8, B_{12}, B_{16}$), (b) unweighted $\tau$-sector rank-$1$ refutation ($F_A = 1 > \phi^{-1}$), and (c) unbounded-valence treewidth-$1$ star tensors ($K_{1,N}$).

## Explicit Scope & Non-Claims

- **Ordinary BPP versus BQP remains strictly open.** Nothing in this package proves unconditional classical simulation lower bounds or circuit lower bounds against arbitrary classical $\mathrm{BPP}$ decision algorithms; the tensor-network obstructions constrain restricted state-representation classes (routing-factorized bounded-valence / bounded-separator networks and fixed-budget adaptive sums).
- **Astronomically conservative base-gap constant:** While $\Delta_*(k) \ge B_*^{-4 d_*}$ is explicit and FLW-free, it is doubly exponential in $k$ and is not claimed as a practical finite-$N$ constant.
- **Informal AI-assisted preprint:** Proofs, exposition, and executable checks were developed with AI assistance; formal coverage is zero (`formal_coverage = 0`, see [`lean-certification-plan.md`](lean-certification-plan.md)), and this package has **not** undergone external human peer review.

## Reproducibility

Requires Python 3.10+ (standard library only, zero external packages, **100% zero-float exact arithmetic**, zero `assert` statements; tested on Python 3.13.7 and Python 3.14.10; typical runtime ~15–25 seconds):

```bash
python -O -u -B -W error verify.py
```

`verify.py` executes 10 exact verification modules (`864,898` exact assertions in `int`, `Fraction`, $\mathbb{Z}[u]$, $\mathbb{Q}(u)$, $\mathbb{Q}(\zeta, u)$, and $\mathbb{Z}[\zeta_{10}][\sqrt{t}]$) reproducing every finite algebraic, matrix, Gram, Stirling, $LDL^\top$, separator, and counterexample verification cited in `manuscript.tex`.

To rebuild `manuscript.pdf` deterministically with Tectonic 0.17.0 using its default TeXLive 2022.0 bundle (`SOURCE_DATE_EPOCH=1797465600`, corresponding to `2026-12-17T00:00:00Z`; SHA-256 `93973478E146221C0ACA42F4FAA8991B9BA57692ABA058EE7219014819EC9F2C`, reproducible bit-for-bit on the same TeX bundle):

```bash
SOURCE_DATE_EPOCH=1797465600 tectonic manuscript.tex
```

On Windows PowerShell:

```powershell
$env:SOURCE_DATE_EPOCH="1797465600"; tectonic manuscript.tex
```

## License

Released under [CC BY 4.0](LICENSE).
