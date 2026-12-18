I'll start with targeted literature searches on the cited priors, using snippets only, before reading the frozen manuscript.

The first search pass confirmed several citation identities and missed Mann–Bremner, the FLW §6 locator, and a few equation-level attributions. I'll run a short second pass on those, then read the disclosure and bibliography sections.

Citation identities for FLW §6 and the design papers are in place. I’ll check the manuscript’s bibliography and the disclosure files against those sources, including Mann–Bremner and the inverse-closed corollary.

**Verdict: GO-WITH-NOTES**

**BLOCKER: 0 | MAJOR: 0 | MINOR: 0**

No confirmed contradiction, misattribution, or scope error turned up in the audited text. The notes below are locators that search snippets did not display, plus checks this lens did not run. They are not demonstrated mistakes. Ordinary BPP versus BQP is stated as strictly open in `manuscript.tex` (Section 6, non-claims), `README.md`, `CITATION.cff`, `lean-certification-plan.md` (`formal_coverage = 0`), and the `.zenodo.json` description. The manuscript is explicit that it is informal AI-assisted mathematics with executable checks, not a Lean proof and not human peer review.

## Findings

1. **NOTE** — Mann–Bremner, `manuscript.tex` around the calibration paragraph that quotes Theorem 8 (the displayed length with \(\lambda n\lceil\log_2(4t)\rceil^2 t^5 t^{3.1/\log 2}[t\log C_n+\log(1/\epsilon)]\)) and Definition 3.  
   Snippets of arXiv:1711.00686 confirm the title, authors Ryan L. Mann and Michael J. Bremner, and **Corollary 9**: in the path model at \(k=5\) or \(k\ge 7\), random braids on \(2n\) strands of length scaling as \(n(n+\log(1/\epsilon))\) form an approximate unitary **2-design**. That matches the manuscript’s “Corollary 9 specializes to \(t=2\)” and the claim that quadratic strand-count scaling already has a stated precedent. The Theorem 8 prefactor, the Catalan factor \(C_n\), and the Definition 3 sign caveat were not visible in snippets.  
   **Fix:** none on this evidence. If a full-text pass shows a different theorem number or prefactor, retarget only that sentence.

2. **NOTE** — Aharonov–Jones–Landau, `manuscript.tex` convention paragraph citing Definition 2.5, Claim 2.6, and “path-model formulas following Definition 3.2” (`ajl09` = Algorithmica **55** (2009) 395–421, arXiv:quant-ph/0511096).  
   arXiv HTML shows Definition 2.5 as \(\rho_A(\sigma_i)=A E_i+A^{-1}I\) and Claim 2.6 as \(\lambda_\ell=\sin(\pi\ell/k)\). Both match the manuscript. The unitary path model on that HTML is Definition 2.13; Definition 3.2 was not displayed (a Theorem 3.2 was). The sign check \(\rho(\sigma_j)=-\rho_A(\sigma_j)\) with \(R^{\tau\tau}_0=e^{-4\pi i/5}=A^3\) and \(R^{\tau\tau}_\tau=e^{3\pi i/5}=-A^{-1}\) is consistent, and squared generators agree.  
   **Fix:** none unless the journal PDF uses a different number; then cite the path-model definition that actually carries those formulas.

3. **NOTE** — Brandão–Harrow–Horodecki internal numbers, calibration table and the paragraph citing Theorem 5 and Corollaries 6–7 as the inverse-closed algebraic-entry extension (`bhh16` = CMP **346** (2016) 397–434, arXiv:1208.0692).  
   Snippets confirm authors, journal, year, and the \(O(t^{10}n^2)\) local-random-circuit \(t\)-design theorem, including the Nachtergaele gap input. They do not display “Corollary 7” or the phrase “inverse-closed.”  
   **Fix:** none on this evidence.

4. **NOTE** — Kato–Furrer–Murao Eq. (34), calibration item on anyonic entanglement (`kfm14` = PRA **90** (2014) 062325, arXiv:1310.4140).  
   The paper identity matches. Eq. (34) itself did not appear in snippets. The stated specialization “squared weight \(\mathfrak{d}_c/\phi^s\)”, i.e. \(t^s\) on charge 0 and \(t^{s-1}\) on charge \(\tau\), is algebraically right (\(\phi/\phi^s=t^{s-1}\)) and matches the rainbow saturation \(F_{s-1}t^s+F_s t^{s-1}=1\) proved in the manuscript (checked by hand for \(s=1,2,3\)).  
   **Fix:** none unless the equation number differs in the PRA PDF.

5. **NOTE** — Remaining internal labels not shown in snippets: Anshu–Arad–Vidick “Lemma 1 (PRB) / Lemma 2 (arXiv:1602.01210v1)”; Harrow–Mehraban Theorems 8–9 and Definition 2; Singh–Pfeifer–Vidal–Brennen arXiv:1311.0967 (search returned no usable abstract; the bib title is the standard anyonic MPS/TEBD paper); Schuster–Haferkamp–Huang Science **389** (2025) 92–96 pagination.  
   What snippets do confirm is used correctly: AAV is the detectability lemma (PRB **93**, 205142 (2016)); Harrow–Mehraban is \(\mathrm{poly}(t)\,n^{1/D}\) lattice depth (CMP **401** (2023) 1531–1626); SHH is log-depth patch gluing (arXiv:2407.07754). The table’s remark that \(O_t(\log(n/\epsilon))\) is \(O_t(N)\) at error \(e^{-cN}\) is arithmetic, not an overclaim. Liu–Hulse–Marvian (arXiv:2408.14463) is cited as the relative-phase phenomenon the Cassini threshold instantiates, not as a proof of the factor 5.  
   **Fix:** none on this evidence.

6. **NOTE** — Freedman–Larsen–Wang and Nobbe are accurately separated (this is a confirmation, recorded so it is not re-litigated).  
   arXiv HTML of math/0103200 states Theorem 6.2 verbatim: except when \(g+n=1\), the pure mapping-class image is dense in \(\mathrm{PU}(\dim V)\). CMP **228** (2002) 177–199 matches `flw02b`. The manuscript’s split (Theorem 0.1 for the braid-image special-unitary containment at \(r=5\); Section 6 for projective mapping-class density) matches that paper’s structure. Nobbe, doi:10.5281/zenodo.19299568 (28 March 2026), proves \(\mathfrak{su}(F_{k+1})\oplus\mathfrak{su}(F_k)\oplus\mathfrak{u}(1)\) for \(k\le 4\) consecutive braid generators, imports a Larsen–Wang density theorem, and leaves general \(k\) open. The manuscript says exactly that, and correctly distinguishes it from \(\overline{\rho(\Gamma_M)}^\circ=\mathrm{SU}(F_{M-1})\times\mathrm{SU}(F_M)\) with determinants in the finite group \(\mu_5\) (no continuous \(\mathfrak{u}(1)\) in the identity component).  
   **Fix:** none.

## Adversarial checks that did not yield a defect

These were checked from the frozen `manuscript.tex` by hand. They are not a substitute for `verify.py`.

- **Quantifiers that look easy to break are fenced.** Full-space \(\mathrm{U}(F_{N-1}+F_N)\) designs are blocked at \(k=1\) by the traceless charge observable \(X\). The quadratic \(\Theta_{k,c}(N^2)\) lower bound is stated only for the walk \(M_N^{(k)}\), including resonant orders, not for arbitrary braid words. The explicit gap \(B_*^{-4d_*}\) is labeled doubly exponential and not practical. Parallel depth \(O_k(\log(1/\epsilon))\) becomes \(O_{k,c}(N)\) at error \(e^{-cN}\), and the comparison table says so.
- **Cable-slide does not silently cover non-contiguous cuts.** \(\mathrm{OSR}(J_A W_A|_c)=1\) is only for nonempty proper contiguous intervals, with \(J_A=\mathrm{SWAP}_{\mathrm{out}}\) when the canonical route flips the side. Unpermuted negative controls are reported at ranks 4, 9, 25. The Garside rainbow on the bond-dimension-1 vacuum, \(r_0+r_\tau=F_{N/2+1}\), is the contiguous-versus-alternating separation, not a counterexample to the contiguous claim.
- **Planar binary TTNs are not confused with MERA/PEPS.** Corollary 2 uses one centroid edge (\(\lceil N/3\rceil\le |A|\le\lfloor 2N/3\rfloor\), \(C_N\le 2\)). Adaptive tree choice cannot dodge the all-cut event, because every planar binary tree’s centroid leaf set is one of the \(2^N-2\) cuts. Multi-wire planar separators stay conditional on an embedding, ordered boundary, charge-conserving factorization, and \(m=o(N)\). Non-outerplanar grids and \(d\ge 3\) grids are excluded from the unconditional statement. The star \(K_{1,N}\) is an explicit treewidth-1, unbounded-valence escape.
- **Counts and small identities match.** With \(F_0=0,F_1=1\), \(m_0(2)=23\), \(m_0(3)=25\), \(m_0(4)=26\), \(m_0(64)=38\) (\(F_{36}=14930352<2^{24}<F_{37}\)). \(\sum_{n=1}^{9}C_n=6917\). Cassini as used, \(F_{M-1}^2-F_{M-2}F_M=(-1)^M\), is the standard identity. The \(B_3\) trace equals \(2-\sqrt{5}\) with conjugate \(2+\sqrt{5}>2\). \(\|\sigma_\pm(F)\|_F^2=2\phi^3=4\phi+2<9\), and the Galois Gram determinant is 1. The small-cut union-bound integer \(15(16/15)^{16}(5/8)^{15}(10/9)^2\) is about \(0.045<1\).
- **All-cut union bound is not an obvious \(2^N\) blow-up.** Singleton cuts are deterministic (\(\Lambda_A=t<9/10\)). Large cuts use a 64th-moment Markov bound with \(\phi^{63}(9/10)^{64}>2^{16}\). Small cuts use centered variance and a binomial entropy bound. Design transfer errors are \(D^{32}e^{-64N}\) times a \((10/9)^{O(N)}\) factor, which is still \(e^{-\Omega(N)}\) because \(D<\phi^N\).

## Verification scope

**Done.** Ten-plus web searches, snippets only (no URL fetch): Mann–Bremner 1711.00686, Liu–Hulse–Marvian 2408.14463, FLW math/0103200 including Theorem 6.2, AJL quant-ph/0511096, BHH 1208.0692, Nachtergaele CMP 1996, Anshu–Arad–Vidick 1602.01210, Harrow–Mehraban 1809.06957, Schuster–Haferkamp–Huang 2407.07754, Kato–Furrer–Murao 1310.4140, Pfeifer–Corboz–Buerschaper–Aguado–Troyer–Vidal 1006.3532, Nobbe 10.5281/zenodo.19299568. Local reads of the frozen `manuscript.tex` (statements, proofs of Theorems 1 and 5, Section 5.1 statement, Section 6 calibration and bibliography), `README.md`, `CITATION.cff`, `.zenodo.json`, and `lean-certification-plan.md`. Hand checks listed above.

**Not done.** No `Fetch`, no shell, no `verify.py`, no Tectonic PDF rebuild, no subagents, no git writes, no edits. Snippets do not certify internal equation numbers in long papers. Absence of a hit is not evidence of novelty and is not scored as an error. The reported \(1{,}125{,}478\) exact checks, Checks 11–12, and the AST guard were not executed here.
