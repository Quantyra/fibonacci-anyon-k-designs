# Constant-Gap Charge-Preserving Fibonacci Anyon k-Designs in Quadratic Sequential Length Without Projective-Density Imports and All-Cut Tensor-Network Obstructions

**Author:** Daniel Fredriksen (Quantyra Inc., ORCID [0009-0002-9123-7435](https://orcid.org/0009-0002-9123-7435)) · [Manuscript](manuscript.pdf) (23 pages) · [LaTeX source](manuscript.tex) · [Prospective Lean plan](lean-certification-plan.md)

## Summary

This standalone preprint package constructs approximate **charge-preserving** (two-sector product-Haar) unitary $k$-designs for $G_N = \mathrm{U}(F_{N-1}) \times \mathrm{U}(F_N)$ on the non-tensor-product $N$-strand Fibonacci anyon fusion space $\mathcal{H}_N = V_{N,0} \oplus V_{N,\tau}$ ($\dim V_{N,0} = F_{N-1}$, $\dim V_{N,\tau} = F_N$) in the $k$-th moment operator norm. Restricting to either irreducible fusion sector $V_{N,0}$ or $V_{N,\tau}$ yields an ordinary approximate unitary $k$-design on $\mathrm{U}(V_{N,c})$, whereas full-space $\mathrm{U}(F_{N-1}+F_N)$ designs are unconditionally obstructed at the first moment by the traceless conserved observable $X = \Pi_0/F_{N-1} - \Pi_\tau/F_N$ ($\|M_N^{(1)} - P_{\mathrm{Haar}(\mathrm{U}(F_{N-1}+F_N))}^{(1)}\|_{\mathrm{op}} \ge 1$ at every braid length).

1. **Elementary FLW-free Lie closure and exact Cassini resonance threshold (Theorem 1):** Proves unconditionally—without importing Freedman--Larsen--Wang (2002) as a theorem—that the squared-braid subgroup $\Gamma_M = \langle \sigma_1^2, \dots, \sigma_{M-1}^2 \rangle \le B_M$ has closure identity component $\overline{\rho(\Gamma_M)}^\circ = \mathrm{SU}(F_{M-1}) \times \mathrm{SU}(F_M)$ for every $M \ge 4$ via a $B_3$ Galois-conjugate trace argument, an explicit $8$-dimensional real $\mathfrak{su}(3)$ Lie closure on $V_{4,\tau}$, and an inductive $M \ge 5$ single-unit block double commutator. Proves the exact phase-resonance threshold $\ker H_M^{(k)} = \operatorname{im} P_M^{(k)} \iff k < 5 F_{M-1} F_M$ ($30$ on $B_4$, $75 > 64$ on $B_5$), certified alongside an exact $16$-sector $\mathbb{Q}(u)$ $LDL^\top$ gap enclosure $\frac{1259}{10000} < \Delta(H_4^{(2)}) < \frac{1260}{10000}$.
2. **Factorial-free general-$k$ overlapping-interval bound $(O_k)$ (Lemmas 1–2 and Theorem 2):** Establishes a $64$-case weighted recoupling identity in $\mathbb{Z}[u]/(u^4+u^2-1)$, Weierstrass--Gershgorin permutation Gram bounds, and a two-sector colored Schur--Weyl invariant-space spanning lemma, then constructs a bijective formal orthogonal-label synthesis map $T$ ($T^\dagger T = G_A \otimes G_B \otimes G_C$) and exact isometries $E_{AB}, E_{BC}$ with zero permutation mismatch to prove $\|P_{AB}^{(k)} P_{BC}^{(k)} - P_{ABC}^{(k)}\|_{\mathrm{op}} < 10^{-3}$ for all $k \ge 2$ and $|A|,|B|,|C| \ge m_0(k) = \min\{m \ge 6 : F_{m-1} \ge 2^{12} k^2\} = O(\log k)$ ($m_0(64) = 38$), stress-tested at $k=3$ on $(6,6,6)$ via exact $72\times 72$ ($\mathbb{Q}(u)$) and $144\times 144$ ($\mathbb{Q}$) $LDL^\top$ certificates, independent recomputation of all $5{,}184$ unmatched cross-Gram entries, and the complete $6\times 6$ unrestricted quadratic-form restriction $C M_{\mathrm{unrestricted}} C^\top = -\frac{3}{4} G_{\mathrm{glob}}$.
3. **Explicit algebraic-integer base gap and uniform physical spectral gap $\Omega_k(1)$ (Theorem 3):** Uses exact $\mathbb{Z}[u]$ integrality of $H_M^{(k)}$, the exact non-real Galois-embedding Frobenius norm $\|\sigma_\pm(F)\|_F^2 = 2\phi^3 < 9 < 16$, and embedding invariance of matrix rank (no $\binom{d}{r}$ factor) to derive the explicit unconditional base gap $\Delta_*(k) \ge B_*^{-4 d_*}$ (honestly noting that $B_*^{-4 d_*}$ is astronomically conservative), and lifts it via overlapping block-pair partitions and Halmos's two-subspace anticommutator bound ($K^2 \succeq \frac{499}{500} K$) to $\Delta(H_N^{(k)}) \ge \frac{499}{1000}\Delta_*(k) = \Omega_k(1)$ for every $N \ge m_0(k)$.
4. **Sharp $\Theta_{k,c}(N^2)$ sequential mixing, $O_k(\log(1/\epsilon))$ brickwork depth, and finite-$N$ Porter--Thomas anti-concentration (Theorem 4 and Corollary 1):** Separates physical gap $\Delta(H)$ from walk mixing gap $g(M; P) := 1 - \|M - P\|_{\mathrm{op}}$, proves $g(M_N^{(k)}; P_N^{(k)}) = \Theta_k(1/N)$ and sharp sequential length $L_{\mathrm{sequential}}(e^{-cN}) = \Theta_{k,c}(N^2)$, proves $\|D_N^{(k)} - P_N^{(k)}\|_{\mathrm{op}} \le (1 + \gamma_k/4)^{-1/2}$ ($O_k(\log(1/\epsilon))$ parallel depth) for the independent alternating two-layer brickwork ensemble via the detectability lemma (Anshu--Arad--Vidick 2016), and certifies fixed-order Porter--Thomas moments ($1 \le j \le 64$) and finite-$N \ge 38$ Paley--Zygmund anti-concentration ($\Pr[Z \ge 1/2] \ge 1/8 - o(1)$) on $V_{N,0}$.
5. **All-$2^N$-cut exponential contraction, conditional routed tensor-network obstructions, and three targeted counterexamples (Theorem 5 and Proposition 1):** Certifies $\Lambda_A(W_N\ket{\Omega_N}) < (9/10)^{\min(|A|,N-|A|)}$ simultaneously across all $2^N - 2$ nontrivial cuts in length $\Theta(N^2)$, deriving restored $\phi C$-weighted separator lower bounds of $2^{\Omega(N)}$ (unconditional for contiguous 1D MPS, and conditional on a constructive routed-factorization hypothesis for bounded-degree TTN), $2^{\Omega(N/\log N)}$ (routed 1D MERA), $2^{\Omega(\sqrt{N})}$ (routed 2D PEPS), and $2^{\Omega(N^{1/d})}$ (routed $d$-grids), paired explicitly with three targeted counterexamples: (a) joint split-cup compression failure ($t^2 \neq t^4$ on $B_8, B_{12}, B_{16}$) accompanied by exhaustive certification of all $232{,}302$ routed-vacuum compression entries, (b) explicitly normalized $\tau$-sector and mixed-sector unweighted refutations ($F_A = 1 > \phi^{-1}$ in exact $\mathbb{Q}(\sqrt{t})$), and (c) unbounded-valence treewidth-$1$ star tensors ($K_{1,N}$) with minimum leaf-subset cut $\min(|A|, N-|A|)$.

## Explicit Scope & Non-Claims

- **Ordinary BPP versus BQP remains strictly open.** Nothing in this package proves unconditional classical simulation lower bounds or circuit lower bounds against arbitrary classical $\mathrm{BPP}$ decision algorithms; the tensor-network obstructions constrain restricted state-representation classes (approximants obeying the constructive routed-factorization hypothesis and fixed-budget adaptive sums).
- **No full-space $\mathrm{U}(F_{N-1}+F_N)$ design:** Charge conservation obstructs full-space $\mathrm{U}(\mathcal{H}_N)$ designs at $k = 1$ with operator-norm error $\ge 1$ at every braid length; our designs target $G_N = \mathrm{U}(F_{N-1}) \times \mathrm{U}(F_N)$ and its irreducible sector restrictions $\mathrm{U}(V_{N,0})$ and $\mathrm{U}(V_{N,\tau})$.
- **Astronomically conservative base-gap constant:** While $\Delta_*(k) \ge B_*^{-4 d_*}$ is explicit and FLW-free, it is doubly exponential in $k$ and is not claimed as a practical finite-$N$ constant.
- **Informal AI-assisted preprint:** Proofs, exposition, and executable checks were developed with AI assistance; formal coverage is zero (`formal_coverage = 0`, see [`lean-certification-plan.md`](lean-certification-plan.md)), and this package has **not** undergone external human peer review.

## Reproducibility

Requires Python 3.10+ (standard library only, zero external packages, **100% zero-float exact arithmetic**, defensive zero-denominator and symmetry guards, zero `assert` statements; tested on Python 3.13.7 and Python 3.14.10 in both optimized and standard modes; typical runtime ~22–28 seconds):

```bash
python -O -u -B -W error verify.py
python -u -B -W error verify.py
```

`verify.py` executes 10 exact verification modules (`1,102,844` individual exact check invocations—many of which are componentwise matrix/entry verifications rather than independent mathematical propositions—in `int`, `Fraction`, $\mathbb{Z}[u]$, $\mathbb{Q}(u)$, $\mathbb{Q}(\zeta, u)$, and $\mathbb{Z}[\zeta_{10}][\sqrt{t}]$) reproducing every finite algebraic, matrix, Gram, Stirling, $LDL^\top$, routed-vacuum compression, illustrative graph-separator, and counterexample check cited in `manuscript.tex`.

To rebuild `manuscript.pdf` deterministically with Tectonic 0.17.0 using its default TeXLive 2022.0 bundle (`SOURCE_DATE_EPOCH=1797465600`, corresponding to `2026-12-17T00:00:00Z`; 23 pages; SHA-256 `1B3382F1F22A18ED7D28772FADD0A28C03FF408F262CDD17C59BD199A012869B`, reproducible bit-for-bit on the same TeX bundle):

```bash
SOURCE_DATE_EPOCH=1797465600 tectonic manuscript.tex
```

On Windows PowerShell:

```powershell
$env:SOURCE_DATE_EPOCH="1797465600"; tectonic manuscript.tex
```

## License

Released under [CC BY 4.0](LICENSE).
