Lens report follows; the audit is complete. Plan mode was active, but this task is read-only and I changed nothing; no plan file was written because this session has no write tool.

# Three-Lens Review — `fibonacci-anyon-k-designs` v2.0.0, lens: PROOFS AND QUANTIFIERS (fable, round-01)

**Verdict: `GO-WITH-NOTES`**

**Severity tally: `BLOCKER: 0 | MAJOR: 0 | MINOR: 8`**

I found no false statement, sign, phase, normalization or constant error in Theorems 1–7, Lemmas 1–2, Corollaries 1–2 or Proposition 1. The minors are proof-step gaps, definitional gaps and wording mismatches. None changes a stated result. Ordinary BPP versus BQP remains strictly open and nothing in the packet claims otherwise.

## Findings

Line numbers are given where I read the frozen file directly (`manuscript.tex` L1–199, `README.md` L1–14). Elsewhere I anchor by `\label`, theorem number, quoted text or function name.

**1. MINOR — The tensor-network classes in the headline "unconditional" claims are never defined.**
- Where: `manuscript.tex`, §5 paragraph "Constructive routed-factorization hypothesis" ("any standard 1D Fibonacci MPS"), the last sentence of Theorem 6(1), and Corollary 2 (`cor:uncond-ttn`).
- Issue: "planar binary fusion-tree Fibonacci TTN", "sector-graded bond" and "ungraded bond … projected onto $V_{s,0}\oplus V_{s,\tau}$" have no definition. The proof uses exactly one property: across each tree edge isolating contiguous $A$, $\Phi=\bigoplus_c\sum_{\alpha\le D_{e,c}}\psi_{A,c,\alpha}\otimes\psi_{A^c,c,\alpha}$ in $U_{\mathrm{tree}(A)}$ coordinates. So "every TTN" quantifies over an implicit class.
- Fix: add a Definition (charge-graded anyonic MPS/TTN as in Pfeifer et al. and Singh et al.) stating that property. Define the ungraded variant or drop it.

**2. MINOR — Proposition 1(1), proof step (iii): the stated inference is not a valid braid principle.**
- Where: `manuscript.tex`, proof of `prop:counterexamples`, "(iii) … never cross each other and trace identical crossings … so by braid isotopy … unbraided parallel cable".
- Issue: identical crossing data does not imply a cable in general. Take a pair $a,b$ with $o$ over both and $u$ under both, and let $u$ pass over $o$ between them. The heights are cyclic ($o>a>u>o$), no Reidemeister III move applies, and the pair is not a cable.
- Why the conclusion still holds here: every strand pair in $(W_L\otimes W_R)\Sigma_A$ crosses at most once, and a global height order exists: [evens $\le 2j$] < [$2j{+}1,2j{+}2$] < [later evens] < [other odds]. That makes it a layered braid with the pair at adjacent heights.
- Fix: add that sentence. The stated scope $N\in\{8,12,16\}$ is covered exhaustively by Check 10; only the in-proof remark "across all even $N\ge 4$" depends on it.

**3. MINOR — Theorem 6(1) proof leaves three steps asserted.**
- Where: `manuscript.tex`, proof of `thm:cable-slide-ttn` Part (1).
- (a) The opening reduction handles changes of the internal tree on $A$ only; independence of the exterior tree on $(L,c,R)$ is not mentioned. It follows the same way, by right-multiplying with $I\otimes F_{\mathrm{ext},c}$.
- (b) "Mac Lane pentagon coherence" is cited for "any two trees differ by $F$-moves". That fact is connectivity of bracketings; coherence gives path-independence.
- (c) Two identifications are used without statement: the stable positive shuffle word equals the cable braiding $c_{L,A}\otimes\mathrm{id}_R$, and the registers of `eq:routed-decomp` are isometric to $\mathrm{Hom}(c,\tau^{\otimes s})\otimes\mathrm{Hom}(0,c\otimes\tau^{\otimes(N-s)})$.
- I checked all three and both cases $S(A)=A$ and $S(A)=A^c$; `eq:cable-slide-factor` and `eq:cable-slide-osr` are correct. Fix: one short lemma.

**4. MINOR — Theorem 6(3) hypotheses (i)–(ii) are partly informal.**
- Where: `manuscript.tex`, `thm:cable-slide-ttn` Part (3), items (i)–(iv).
- Issue: "genuinely planar embedding isolates…" and "no additional non-planar boundary-wire braiding" are not checkable predicates. The proof uses only this: $\Phi=(\mathrm{id}_L\otimes f_A\otimes\mathrm{id}_R)\circ g$ with $f_A:\bigotimes_j W_j\to\tau^{\otimes|A|}$, $g:0\to L\otimes\bigotimes_j W_j\otimes R$, $W_j=D_{j,0}\cdot 0\oplus D_{j,\tau}\cdot\tau$.
- Under that hypothesis `eq:multiwire-sep` is correct (resolution of identity on $\bigotimes_j b_j$ gives $F_{k-1}+F_k=F_{k+1}$ channels).
- Fix: state that factorization as the formal hypothesis and keep (i) as motivation. The lemma is correctly labelled conditional everywhere.

**5. MINOR — "All contiguous cuts" overstates Check 11's coverage relative to Theorem 6(1)'s quantifier.**
- Where: `manuscript.tex`, proof of Theorem 6(1) ("all 12 contiguous cuts of $N=6$ … all 25 contiguous cuts of $N=8$"); `README.md` L12 ("all $12+25+1=38$ cuts"); `verify.py`, `run_check_11_cable_slide_catalan_and_planar_sep`, line `if len_a < 2 or len_a > n_val - 2: continue`.
- Issue: the theorem quantifies over every nonempty proper contiguous interval, which is 20 at $N=6$ and 35 at $N=8$. The check skips the 8 and 10 singleton-side cuts.
- Risk: none mathematically, since one tensor factor is 1-dimensional there.
- Fix: write "all cuts with $2\le|A|\le N-2$", or add the singleton-side cuts to the loop.

**6. MINOR — `OSR` is undefined, and several symbols collide.**
- `OSR` first appears in the abstract and `eq:cable-slide-osr` with no definition. The intended bipartition is (in₁,out₁)|(in₂,out₂).
- Corollary 1 uses $t$ for the number of brickwork cycles while $t=\phi^{-1}$ globally.
- `eq:multiwire-lb` puts $\mathcal F_N$ (fidelity) and $F_{m+1}$ (Fibonacci) in one formula.
- $U_4$, $U_M$ (L167, L174) and $U_j^{(2)}$ (L93) denote braid matrices, against the $F$-move $U_j$ (L70).
- $\pi_0$ (L167) is a sector projection; Remark 1 uses $P_1,P_2$ for Legendre polynomials beside the projectors $P_j^{(2)}$; $k$ is design order, AJL level (L73) and $\tau$-wire count.
- Fix: define OSR and rename the cycle count and the braid matrices.

**7. MINOR — Two stated reasons are not the operative ones.**
- `manuscript.tex` L179: "Because $[\mathfrak{su}(a),\mathfrak{su}(b)]=0$, the double commutator … annihilates both diagonal blocks". The actual reason is that the upper-left block of $W_C$ is $|\alpha|^2H_1$, which commutes with $H_1$. The displayed block $-H_1BH_2=+i\alpha\bar\beta E_{11}$ is correct.
- Proposition 1(3): "represents every … table … exactly, *because* separating any leaf subset … has minimum edge-separator size". Exactness comes from the hub tensor; the separator count only explains why no capacity obstruction arises.

**8. MINOR — README wording.**
- `README.md` L7: "Section 5 breakthroughs" is promotional language absent from the manuscript. Use "additions".
- LaTeX escapes (`i.e.\ `, `Phys.\ Rev.\ B`) appear in Markdown at L10 and Summary item 4.
- Otherwise `README.md`, `CITATION.cff`, `.zenodo.json` and `lean-certification-plan.md` match the manuscript's statements, thresholds, conditionality labels and non-claims.

**9. NOTE — Check 11's coverage of Theorem 6(3) is counting arithmetic only.** The "asymmetric multi-wire sum" inequality is implied by `chan_tot[k] <= F_{m+1}`; no multi-wire network is instantiated. The manuscript describes this accurately. The $N=8$ ranks $(1,2)$ and $(1,1)$ in Theorem 7(1) saturate $F_{m+1}$ at $m=3,2$ with unit wires and could be cited as the concrete instance.

**10. NOTE — Hardcoded matrices and no cross-implementation check.**
- `b4_v0`, `b4_vt` (Check 02) and `u4` (Check 01) are typed in. I confirmed by hand that they match the path model.
- The three braid implementations (`build_rho_sq_c8`, Check 10's `apply_braid`, `_apply_gen_e`) are never compared with each other. Yang–Baxter is tested only for `_apply_gen_e` on $V_{6,0}$.
- `exp_block_ranks` and the star `exp_amp0` values are pins validated against computed quantities.
- Suggest a short equality test on $B_4$.

**11. NOTE — No unjustified finite-to-general extrapolation found.** Each all-$N$ or all-$k$ statement has an analytic proof, with code as corroboration only:
- Step C (code $M=5,6$) and Cassini (code $M\le 30$).
- The Theorem 2 constants (code $k\in\{2,3,4,64\}$).
- The small-cut mean margin (code $N\le 80$).
- Catalan centroid (code $N\le 10$), cable-slide (code $N\le 10$) and Garside rainbow (code $N\le 12$).

**12. NOTE — Asymptotics.** Theorem 5(2) and Corollary 2 hold for "all sufficiently large even $N$" with no explicit $N_0$. The length $L=\lceil 64N(N-1)/\gamma_{64}\rceil$ hides the doubly exponential $\gamma_{64}$. Both are disclosed.

## Verification scope

**Performed (by hand, from the packet):**
- **Conventions:** $F^2=I$, $R^2=\mathrm{diag}(\zeta,\zeta^3)$, AJL sign $\rho=-\rho_A$ with $A=\zeta$, $A_4$ folding and weights.
- **Theorem 1:**
  - $\alpha=-t^2$, unitarity of $FR^2F$, $\mathrm{Tr}(UV^{-1})=1-2t$, the normalizer argument.
  - The $U_4$ conjugation, $Z_1,Z_2,[Z_1,Z_2]$, and Step C block algebra.
  - Determinant character $\zeta^{-2q(-1)^M}$, thresholds 30 and 75, and the central-phase exclusion of $\Psi_{\mathrm{res}}$.
- **Remark 1:** $P_2(1-2t)=7-12t$, gap $4-6t$, kernel dimension 8.
- **Lemmas 1–2:** all five case classes of the 64-case identity, the row-sum and Weierstrass bound, the Gram formula.
- **Theorem 2:**
  - Isometry of $E_{AB},E_{BC}$ and the factorization $M_{\mathrm{formal}}=\bigoplus_\pi\bigotimes_rK^{(h_r,j_{\pi(r)})}$.
  - $K^\infty$ rank one, $S_{h\ne j}=(4-4t)/5$, the singular-value step, and the numerics behind $<10^{-3}$.
  - $m_0(2,3,4,64)=(23,25,26,38)$.
- **Theorem 3:** Galois Gram determinant 1 and trace $2\phi^3$, the norm argument giving $B_*^{-(4r-1)}$, edge multiplicities, Halmos eigenvalues $(1\pm c)(\varepsilon\pm c)$.
- **Theorem 4 and Corollary 1:** both mixing bounds, the $j\le 64$ isometry, the Paley–Zygmund algebra and the $>1/8$ margin, the detectability telescoping.
- **Theorem 5:** genus bound, centered variance, both union bounds and design transfers, the fidelity inequality, the treewidth block argument.
- **Theorem 6:** both naturality cases, SWAP rank $d_Ad_{A^c}$, the three residue classes, the tree count 6,917.
- **Theorem 7:** the balanced-tree state identity, over/under bookkeeping, the palindromic induction, Gram matrices and saturation.
- **Proposition 1:** steps (i)–(iv), the 4-strand cluster argument, the chain values, and the entry count 232,302.
- **`verify.py`:** read all 12 checks and the AST guard against the manuscript's descriptions, and checked the number-field arithmetic helpers and the stated counts (2,142; 224; 2,016; 38; 76).

**Not performed:**
- I did **not** execute `verify.py` or any shell command, did not rebuild the PDF, did not consult the web or literature sources, did not delegate, and made no edits or git writes.
- SHA-256 hashes were not recomputed. The frozen copy was read only for `manuscript.tex` L1–199 and `README.md` L1–14, which matched the packet; everything else was audited from the packet text.

**Limitations (cannot be confirmed in this lens):**
- The runtime total "1,125,478 checks", and that all checks actually pass.
- The 37-page count, the PDF hash and Tectonic claims, and the Python 3.13.7 / 3.14.10 test claims.
- That v1.0.0 content is preserved (v1.0.0 was not in the packet).
- `LICENSE` and `manuscript.pdf` were not supplied.
- External theorem numbering:
  - Anshu–Arad–Vidick Lemma 1 versus 2.
  - Robertson–Seymour "Lemma 2.6": my unverified recollection is that the bag-separator statement is (2.5); worth a check by the literature lens.
  - The FLW, BHH, Mann–Bremner, Harrow–Mehraban and Kato–Furrer–Murao citations.
