# Round-04 prepublication review — `fibonacci-anyon-k-designs` — lens: PROOFS AND QUANTIFIERS (fable)

Candidate `c15794a400e72cf6b3351f6c31c7ebd7358e28c8`, frozen copy, read-only. Plan mode is active but this session has no plan-file or exit-plan tool; since the task is itself a read-only audit, the report is delivered here and nothing was written anywhere.

## 1. Verdict

**GO-WITH-NOTES** — scoped to this lens only. I found no error in any theorem, lemma, proposition or corollary; every finding is about wording, scope clarity, or how `verify.py` is described. I did not execute `verify.py`, rebuild the PDF, or consult primary literature.

## 2. Severity tally

`BLOCKER: 0 | MAJOR: 0 | MINOR: 9`

(plus 9 NOTEs, which are not counted in the tally)

## 3. What I re-derived by hand, and the result

All of the following were recomputed independently and agree with the manuscript.

**Section 1.1 (setup and target)**
- Constants and conventions: `t²=1−t`, `t=ζ+ζ⁴`, irreducibility of `u⁴+u²−1`, `F²=I`, `R²=diag(ζ,ζ³)`.
- AJL conversion: `d=−A²−A⁻²=φ`, `R₀=A³`, `R_τ=−A⁻¹`, hence `ρ(σ_j)=−ρ_A(σ_j)`; the folding and weight rescaling are consistent.
- First-moment obstruction: `X` is fixed by every braid moment operator and killed by the full-space Haar projector; the `k≥1` padding works because `Tr(W_π(X⊗I^{k−1}))=Tr(X)·D^{cyc−1}=0`.
- Interval extension (`eq:interval-ext`): both exterior spaces are nonzero and `G_J⊗I ⊆ G_N`, so kernels, PSD orderings and norms transfer.

**Theorem 1(1), Lie closure**
- Step A: `α=−t²`, `β`, `γ`; `Tr(UV⁻¹)=1−2t=2−√5` (also checked numerically, −0.236); conjugate `2+√5>2` gives infinite order; the odd-order normalizer argument is valid.
- Step B: the actions of `σ₁²,σ₂²,σ₃²` on `e₀,e₁,e₂`; the conjugation formula for `U₄(E₁₂−E₂₁)U₄†`; `Z₁`, `Z₂`, `[Z₁,Z₂]=2i|z|²(E₀₀−E₁₁)`; the 3+4+1=8 count; Goursat.
- Step C: block form of `U_M`; upper-right block of `W_C`; `−H₁BH₂=+iαβ̄E₁₁` (valid for `a=2` and `a≥3`); the final commutator; dimension count `(a+b)²−1`.

**Theorem 1(2), Cassini threshold**
- Centre forces `Δ_sec=qD₀D_τ`; generators act on SU×SU-invariants by `det₀^{qD_τ}·det_τ^{−qD₀}`, which is well defined.
- Exponent `−2q(F_{M−3}F_M−F_{M−2}F_{M−1})=−2q(−1)^M`; thresholds 30 and 75; the witness `Ψ_res` and its padded extensions are invariant under `Γ_M` and not under `G_M`.

**Lemmas 1–2**
- Spot-checked the 64-case identity in every case class (i)–(v) plus several extra tuples.
- Stirling row sums, Gershgorin, Weierstrass; the Gram matrix of the colored contractions and their linear independence for `D_c≥k_c`.

**Theorem 2 (overlap bound)**
- `m₀(2,3,4,64)=(23,25,26,38)`.
- `P_AB P_BC=(P_AB P_C)(P_A P_BC)`; `T†T` is blockwise `G_A⊗G_B⊗G_C`; `E_AB`, `E_BC` are isometries (column norms and `y`-orthogonality via `F` columns).
- The cross-Gram factorises as `⊗_r K^{(h_r,j_{π(r)})}` and the index sets are product sets.
- Independent sanity check at `k=1`: `K^{(h,h)}` has exact singular value 1 on the vectors `√(D_{AB,x}D_{C,c})`, `√(D_{A,a}D_{BC,y})`, as it must.
- Binet prefactor `φ⁻¹/√5=(1+φ²)⁻¹`; `K^∞` is a rank-1 partial isometry; ratio bound `<4ε`; `S_{h,h}=1`, `S_{h≠j}=(4−4t)/5`.
- Eckart–Young closure and the final `<10⁻³` numerics.

**Theorem 3 (base gap and uniform gap)**
- `σ_±(F)†σ_±(F)` has determinant 1 and trace `2φ³`; its eigenvalues are `φ³±2φ^{3/2}`, so `‖σ_±(F)‖_op≈2.89<3`.
- `‖σ(H)‖≤B_*`; the norm argument gives `c_r≥B_*^{−3r}` and `Δ≥B_*^{−(4r−1)}`.
- Block-pair sizes lie in `[2m,3m−1]`; edge multiplicities are in `{1,2}`; `ker K=ker H_N`.
- Halmos 2×2 eigenvalues `±c(1±c)` give `K²⪰(1−2ε)K`, hence the `499/1000` factor.

**Theorem 4 and Corollary 1**
- `g=Δ/(N−1)`; `L₀`; the trial operator `A` commutes with all `ρ(σ_j²)` for `j≠2` and is orthogonal to `im P`; `(1−1/m)^m≥1/4`.
- The isometric `j≤64` reduction; Haar moments; positive-part Paley–Zygmund; the strict `>1/8` algebra.
- The five-line detectability telescoping (including index bookkeeping `χ_{(j−3)/2}`, `χ_{(j−1)/2}`) and the depth formula.

**Theorem 5**
- Haar sector moments and the `k!·a^{1−k}` bound via the genus inequality; centered variance formula and `≤a/D`.
- Large-cut and small-cut union bounds and both design transfers, including `φ⁶³(9/10)⁶⁴>2¹⁶` and `15(16/15)¹⁶(5/8)¹⁵(10/9)²≈0.045<1`.
- Weighted Cauchy–Schwarz; capacity inequality; the treewidth greedy `β=1/3` argument; the adaptive-sum bound.

**Proposition 1**
- (1) The cable argument is valid: the composed braid is layered, the two cup strands are adjacent in level order and never cross. `Π_{V₀}` is the projector onto `c_{N/2}=0`, giving `|F₀₀|²=t²`. `χ` factorises into 4-strand clusters `σ₂⁻¹|Ω₄⟩` for `N≡0 mod 4`, giving `t²` versus `t⁴`. `|b₀₀|²=t²` and the chain value `(1−2t)²=5−8t` check out.
- (2) and (3): all numerics and the star-graph statements hold.

**`verify.py` (read, not run)**
- Read the number-field arithmetic (`_zu_mul`, `_z5_mul`, `_z5_conj`, `_c8_mul`, `_q5_sign`, `_q5_inv`, the `z10_*` helpers), the LDLᵀ enclosure logic, the congruence/block-decoupling scheme, and the Faddeev–LeVerrier routine. I found no bug by inspection.
- Hand-recomputed the loop counts: 2,142 splits, 224 base pairs, 2,016 partitions, 38 commutator triples, 232,302 compression entries, 72 and 144 sector dimensions.
- No `assert` statements and no float operations are visible in the source.

**All-n statements versus finite checks**
- I found no unjustified extrapolation. Every all-`M`, all-`N`, all-`k` claim carries an analytic proof; the finite checks only corroborate.

## 4. Numbered findings

Line numbers are given for `manuscript.tex` lines 1–211. The reader tool's page cap stopped me numbering lines 212–779, so later references use the LaTeX label plus a quoted anchor phrase.

**1. MINOR — Theorem 3(1): the stated reason for "exactly r nonzero roots" is not the operative one.**
- Where: `manuscript.tex`, proof of `thm:constant-gap` Part (1), sentence beginning "Crucially, matrix rank is invariant under every field embedding…"; echoed at line 44 ("embedding-invariant rank and no `binom(d,r)` factor") and line 110.
- Issue: for the non-real embeddings `σ_±(H)` is not normal, so rank `r` does not by itself give algebraic multiplicity `d−r` for eigenvalue 0. The conclusion is still correct, because `det(xI−H)=x^{d−r}q(x)` with `q(0)=±c_r≠0`, and applying `σ` coefficientwise preserves this.
- Fix: replace the rank sentence with the characteristic-polynomial factorisation and reword the abstract and contribution 3 accordingly (for example "embedding-equivariant characteristic polynomial").

**2. MINOR — The headline "unconditional prefix-MPS" bound rests on an undefined object and an unproved one-liner.**
- Where: paragraph "Constructive routed-factorization hypothesis with controlled overhead" ("any standard 1D Fibonacci MPS in the natural strand ordering satisfies…"); `thm:allcut-tn`(3) first bullet; title and line 44.
- Issue: "standard 1D Fibonacci MPS" is never defined, and `C_N≤2` is asserted. Under the natural reading (an MPS over the path labels `c₁…c_N`) I verified it: the middle cut has rank at most `D_e`, and projecting on `c_{N/2}∈{0,τ}` gives at most `D_e` terms per sector.
- Fix: add a two-sentence definition and a three-line lemma.

**3. MINOR — The "conditional non-prefix" bullets are not delineated, in both directions.**
- Where: `thm:allcut-tn`(3) bullet list; line 112; abstract line 44.
- Issue (a): no non-prefix family is shown to satisfy (`eq:routed-fact`)–(`eq:cn-growth`), so the TTN/PEPS/grid/treewidth bounds could be vacuous as stated. Section 5 concedes that routing can increase cut rank, but never says outright that no instance is exhibited.
- Issue (b): the argument of finding 2 applies to any network over path-label sites whose separator is a prefix. The balanced cut of a 1D MERA is the prefix `{1..N/2}`, and a row cut of a row-major PEPS is too, yet both are listed as conditional. That is conservative, but inconsistent with the MPS bullet.
- Fix: add one sentence stating (a); either promote prefix-separator cases to unconditional with the lemma from finding 2, or say explicitly that the classification is deliberately conservative.

**4. MINOR — "proves directly over Z[u]/(u⁴+u²−1)" misdescribes the Lie-closure argument.**
- Where: `manuscript.tex` line 44; `.zenodo.json` description (same phrase).
- Issue: `ρ(σ_j²)` and all of Steps A–C live in `Q(ζ,u)`; only the F-moves and `P_j^{(k)}` are over `Z[u]`. `README.md` and `lean-certification-plan.md` already say it correctly.
- Fix: write "over `Q(ζ,u)`", or drop the ring from that clause.

**5. MINOR — Step C: wrong reason given for the vanishing diagonal blocks.**
- Where: `manuscript.tex` line 175 ("Because `[su(a),su(b)]=0`, the double commutator … annihilates both diagonal blocks identically").
- Issue: the blocks vanish because the upper-left block of `W_C` is `|α|²H₁`, which commutes with `H₁`, and the second commutator with `diag(0,H₂)` of a block-off-diagonal matrix is block-off-diagonal. The claim and the value `+iαβ̄E₁₁` are correct.
- Fix: state that reason.

**6. MINOR — The k=2 remark's "single-sector walk mixing gap" is for a two-generator walk, not `M₄^{(2)}`.**
- Where: `manuscript.tex` line 207.
- Issue: `4−6t` is correct for `½(P₁+P₂)`. But on `V_{4,0}` the generator `σ₃²` acts exactly as `σ₁²`, so the actual walk restricted there is `(2P₁+P₂)/3`. A reader may take `4−6t` as a gap of `M₄^{(2)}`.
- Fix: add a clause saying this is the two-generator (B₃-type) average.

**7. MINOR — Check 05's "exact B₄ projector ranks at k=2,3,4" is not a matrix computation.**
- Where: `manuscript.tex`, parenthetical at the end of the proof of `thm:constant-gap` Part (1); `verify.py::run_check_5_algebraic_integer_base_gap`.
- Issue: the constants `(241, 5005, 109345)` are compared with a closed-form selector count for a single `P_j^{(k)}`; no matrix is built for `k≥2`. The formula itself is right (I checked `k=1→13`, `k=2→241`).
- Fix: describe it as a "closed-form selector-rank count".

**8. MINOR — The headline check count is dominated by integer bookkeeping.**
- Where: `README.md` Reproducibility ("1,114,155 individual exact check invocations"); `manuscript.tex` §6.2 item 1; `verify.py::run_check_6_block_partitions_and_halmos`.
- Issue: by static count (not execution), the partition loop of Check 06 contributes about 779,000 invocations (edge multiplicities, block sizes, pair disjointness), roughly 70% of the total. The 232,302 compression entries are another 21%. That leaves about 10⁵ for everything else. The existing caveat ("componentwise matrix/entry verifications") does not convey this.
- Fix: publish per-module counts, or exclude or aggregate the partition bookkeeping.

**9. MINOR — Notation collisions that obstruct line-by-line checking.**
- `U_j` is the F-move (line 70), but `U` is `R²` (line 144), `U₄:=ρ(σ₃²)` (line 163), `U_M:=ρ(σ_{M−1}²)` (line 170), `U_j^{(2)}` is `ρ(σ_j²)^{⊗2}` (line 93), and `U` is also the Haar/random unitary.
- `P₁,P₂` are Legendre polynomials and projectors in the same sentence (line 207).
- `F` is the recoupling matrix, the Fibonacci numbers, and (as `𝓕`) fidelity and the formal space.
- `K` is a closure group, `ΣQ_i`, and `K^{(h,j)}`; `B` is a block, a sesquilinear form, and part of `B_i`, `B_*`, `B_max`; `c` is a charge, a decay rate, and a principal cosine.
- `γ` is an entry of `V`, and appears in `γ_k` and `γ_cyc`; `α` is an entry of `V`, `x/(1−x)`, and a Schmidt coefficient.
- Fix: rename at least the `U` family and the Legendre symbols.

**10. NOTE — `W_cyc` plays no role in any proof.** Theorem 5(2) holds verbatim without it; only unitary invariance is used. Either say it is cosmetic or remove "connected-permutation" from the claims.

**11. NOTE — "Sufficiently large even N" in Theorem 5(2) is far from small.** With the proof's own constants (`64!·a_c^{−63}` against a per-`N` factor of about 0.46), the large-cut union bound becomes nontrivial only around `N≳400` by my rough estimate. Consider stating an order of magnitude.

**12. NOTE — Two harmless slack items.**
- In the remark after `thm:constant-gap`, "requiring `N≥max(73,…)`": `⌈3N/4⌉≤77N/100` already holds for `N≥38`, and `4m₀(k)≥92` anyway.
- `δ=8ε` carries an unused factor of 2, since `√S_{h,j}≤1` gives `4ε`.

**13. NOTE — Some "witness" checks are weight-level or toy instances.**
- `run_check_9_weighted_separators_and_architectures` uses hand-picked diagonal matrices and hard-coded constants such as `Fraction(233,89)`.
- `verify_sector_witness` in Check 10 operates on Schmidt-weight tuples, not fusion states; realizability needs `a₀≥r₀`, `a_τ≥r_τ`, which is true for `s≥4` but unstated.
- No check exercises `Λ_A`, the all-cut event, the mixing claims, Theorem 2 inside its regime, or Theorem 3 at `k≥2`. The manuscript discloses the last two.

**14. NOTE — "restored" is unexplained revision-history jargon.** It appears at line 44, line 112, the title of Theorem 5(3), the README and Zenodo ("restored sector-weighted capacity inequalities"). Delete the word.

**15. NOTE — Citation dependence, and what I could not check.**
- Not load-bearing: FLW and the AAV detectability lemma (the manuscript proves both results itself).
- Load-bearing but standard: Halmos, Schur–Weyl, closed subgroups of SU(2), Goursat; Robertson–Seymour only for the conditional treewidth bullet.
- Not verified by me: all theorem/lemma numbering in FLW, Mann–Bremner, BHH, Harrow–Mehraban, AAV and Robertson–Seymour ("Lemma 2.6"); the existence and content of the Nobbe 2026 Zenodo preprint; the Science page range for Schuster et al.
- The paragraph criticising Mann–Bremner's Definition 3 and their BHH reduction is the highest-risk prior-work statement and needs primary-source confirmation by the literature lens.

**16. NOTE — Wrapper facts I could not verify.** Exact count 1,114,155; runtimes; "Python 3.13.7 and Python 3.14.10" (I cannot confirm that 3.14.10 exists as of today); Tectonic 0.17.0 with the TeXLive 2022.0 bundle; 29 pages; the PDF SHA-256; the GitHub `v1.0.0` tag URL.

**17. NOTE — Possible TeX fragility for the rebuild lens (low confidence).** `\newcommand{\C}` (line 18) and `\newcommand{\U}` (line 29) come after `hyperref` (line 6). Some hyperref versions define `\C` and `\U` as accent commands under XeTeX, which would make `\newcommand` fail. If the isolated rebuild succeeds this is moot.

**18. NOTE — Hard-coded values in `verify.py`.**
- Compared against computed quantities (genuine checks): `exp_block_ranks`, the chain constants `(5,−8)`, `(−10,17)`, `(34,−55)`, the failing sectors `[(0,0,1,1),(1,1,0,0)]`, the shuffle words, `exp_amp0`.
- The exceptions are in findings 7 and 13.

## 5. Wrapper consistency

`README.md`, `CITATION.cff`, `.zenodo.json` and `lean-certification-plan.md` match `manuscript.tex` on every mathematical claim I compared.

- **Claims compared:** design target, first-moment obstruction, identity-component closure (not raw `Γ_M` inside SU), threshold `k<5F_{M−1}F_M`, `m₀`, overlap bound, `B_*^{−4d_*}`, `499/1000`, `L₀` and the `8L₀`/`4L₀` crossing counts, the `N≥38` Paley–Zygmund statement, "sufficiently large even N", the unconditional-prefix versus conditional split, and the three counterexamples.
- **Disclaimers:** all four wrappers carry the "BPP versus BQP strictly open", "not Lean-certified" and "not peer-reviewed" statements.
- **Overclaims:** none found beyond finding 4 (Zenodo) and finding 8 (README).
- **Other checks:** `SOURCE_DATE_EPOCH=1797465600` is 2026-12-17T00:00:00Z; the bibliography has 13 entries; `LICENSE` exists in the frozen copy and is CC BY 4.0.

## 6. Scope, operations and limitations

- **Performed:** line-by-line mathematical audit of the supplied packet; static reading of `verify.py`; two read-only file reads on the frozen copy (`manuscript.tex` lines 1–211, which match the packet, and the head of `LICENSE`).
- **Not performed:** I did **not** execute `verify.py` or any shell command. I did not rebuild or open the PDF, compute any SHA-256, do web or literature research, perform git operations, edit anything, or use subagents.
- **Limitations:**
  - Statements about `verify.py` passing, its exact check count and its runtime are unverified by me. My count in finding 8 is a static estimate.
  - The `k=3` synthesis code in Check 04 was read for soundness of method (the congruence plus decoupling scheme is sound regardless of the symmetry claim), not traced entry by entry.
  - Line numbers cover only lines 1–211 of `manuscript.tex`.
- **Standing caveat:** this is an informal AI-assisted preprint with executable checks, not a Lean formalization or human peer review. Ordinary BPP versus BQP remains strictly open; nothing in the package bears on it beyond restricted state-representation classes.
