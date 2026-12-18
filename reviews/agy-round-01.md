# Independent Prepublication Review Report — Resources & Reproducibility Lens (`agy`, `round-01`)

- **Paper slug:** `fibonacci-anyon-k-designs` (`v2.0.0`, superseding `v1.0.0` DOI `10.5281/zenodo.25362436`)
- **Frozen candidate commit:** `100aa1c9c4d1402b7a15a14f043cab9c4e52da9c`
- **Immutable frozen copy audited:** `<FROZEN_SNAPSHOT>`
- **Assigned lens role:** Resources and Reproducibility (AGY — Gemini 4 Neon XHigh)
- **Review date:** 2026-12-18

---

## 1. Explicit Verdict

**`GO-WITH-NOTES`**

## 2. Exact Severity Tally

**`BLOCKER: 0 | MAJOR: 0 | MINOR: 3`** *(plus 2 informational `NOTE`s)*

---

## 3. Summary Assessment

All 8 files in the immutable frozen snapshot were audited line-by-line (all 7 tracked text files read in full; `manuscript.pdf` inspected across raw bytes and all 99 FlateDecode-decompressed streams). Live exact verification (`verify.py`) passed `12/12` modules (`1,125,478` exact checks + `1` deliberately failing bootstrap sentinel, exit code `0`) in both `-O` optimized and standard Python 3.14.10 modes under `-u -B -W error` with zero floating-point operations. Isolated deterministic PDF reconstruction via Tectonic `0.17.0` with `SOURCE_DATE_EPOCH=1797552000` in external temp directories reproduced [manuscript.pdf](../manuscript.pdf) **bit-for-bit** (exact SHA-256 `8a8f972e0c49ecb0deebc155b60eea56e76c9b62e70357bbed45a71f3e916d48`, `408,678` bytes, `37` pages, `0` TeX warnings). Encoding hygiene (UTF-8 no-BOM, LF-only, single trailing LF, 0 trailing whitespace), leak scanning (raw + decompressed PDF), metadata cross-consistency, and mathematical/code fidelity across both v2.0.0 upgrades (Theorems 6–7, Corollary 2, Checks 11–12, AST safeguard) and preserved v1.0.0 results (Theorems 1–5, Lemmas 1–2, Corollary 1, Proposition 1, Checks 01–10) contain no blockers or major errors. Three minor precision/notation/guard-completeness polish items are recorded below.

Explicit epistemic status is accurately and consistently maintained across all files: ordinary $\mathrm{BPP}$ vs. $\mathrm{BQP}$ remains strictly open, `formal_coverage = 0` (no Lean certification or human peer review), full-space $\mathrm{U}(F_{N-1}+F_N)$ designs are unconditionally obstructed, and the explicit base-gap lower bound $\Delta_*(k) \ge B_*^{-4 d_*}$ is honestly disclosed as doubly exponentially small in $k$.

---

## 4. Numbered Findings

### Finding 1 — `MINOR`: Cable-Slide Naturality check wording omits the non-singleton-side qualifier (`2 <= |A| <= N - 2`)
- **Locations:**
  - [manuscript.tex](../manuscript.tex#L701) (Proof of Theorem 6(1))
  - [README.md](../README.md#L12)
  - [verify.py](../verify.py#L3715-L3729) (Check 11)
- **Explanation:** Theorem 6(1) carefully states Cable-Slide Naturality for every nonempty proper contiguous interval $A = [p..q] \subsetneq [N]$, explicitly distinguishing $2 \le |A| \le N - 2$ (both $c \in \{0, \tau\}$ nonzero) from singleton-side cuts $|A| \in \{1, N - 1\}$ (only $c = \tau$ nonzero because $F_0 = 0$). However, [manuscript.tex](../manuscript.tex#L701) describes Check 11 as certifying $\operatorname{OSR}(J_A W_A|_c) = 1$ across *"all $12$ contiguous cuts of $N = 6$ ($24$ sector realignments), all $25$ contiguous cuts of $N = 8$ ($50$ sector realignments)"* (echoed in [README.md](../README.md#L12) and the comment at [verify.py](../verify.py#L3715-L3716)). In fact, at $N = 6$ there are $\binom{7}{2} - 1 = 20$ nonempty proper contiguous intervals ($12$ with $2 \le |A| \le 4$ plus $8$ singleton-side cuts with $|A| \in \{1, 5\}$), and at $N = 8$ there are $\binom{9}{2} - 1 = 35$ ($25$ with $2 \le |A| \le 6$ plus $10$ singleton-side cuts with $|A| \in \{1, 7\}$). Line [3728](../verify.py#L3728) intentionally skips `len_a < 2 or len_a > n_val - 2` since singleton-side cuts are trivially rank $1$ ($F_0 = 0, F_1 = 1$).
- **Recommended fix:** Add the explicit qualifier *"non-singleton-side ($2 \le |A| \le N - 2$)"* when citing the $12$ ($N=6$) and $25$ ($N=8$) cut counts in [manuscript.tex](../manuscript.tex#L701), [README.md](../README.md#L12), and [verify.py](../verify.py#L3715) (or, in a future revision, also run the singleton-side $c = \tau$ cases in Check 11).

### Finding 2 — `MINOR`: Unannounced fusion-path notation shift (`(0, 1, ..., 1, 0)` vs. `(c_1, ..., c_N) in {0, tau}^N`) in Section 5.1
- **Locations:**
  - [manuscript.tex](../manuscript.tex#L64) and [L167](../manuscript.tex#L167) (Section 1.1 & Section 2: $N$-tuples over $\{0, \tau\}^N$)
  - [manuscript.tex](../manuscript.tex#L725), [L728](../manuscript.tex#L728), [L743](../manuscript.tex#L743), and [L764-L767](../manuscript.tex#L764-L767) (Theorem 7 and its proof)
- **Explanation:** Section 1.1 defines left-associated fusion paths as $N$-tuples $\mathbf{c} = (c_1, \dots, c_N) \in \{0, \tau\}^N$ (used in Section 2 as $e_0 = (\tau,\tau,0,\tau)$, etc.). In Theorem 7(1), lines [725](../manuscript.tex#L725) and [728](../manuscript.tex#L728) switch without prior declaration to $(N+1)$-tuples with prepended initial vacuum $p_0 = 0$ and numeric `1` encoding $\tau$ ($\ket{(0,1,1,1,1,1,0)} \in V_{6,0}$, $\ket{(0,1,1,1,1,1,1,1,0)} \in V_{8,0}$)—before $\mathcal{P}_{2s,0}$ with prepended $p_0 = 0$ is introduced at line [743](../manuscript.tex#L743). Moreover, line [743](../manuscript.tex#L743) defines entries in $\{0, \tau\}$ ($p_1 = p_{2s-1} = \tau$), while lines [764-L767](../manuscript.tex#L764-L767) immediately mix `1` and $\tau$ in the same sentences (e.g., $\ket{\mathrm{Rainbow}_2} = \ket{(0,1,0)}$ has midpoint $p_1 = \tau$; inserting $(0,1,0)$, $(1,0,1)$, $(1,1,1)$). Mathematically unambiguous, since `1` corresponds to `verify.py`'s binary coding of $\tau$, but slightly jarring for readers.
- **Recommended fix:** State once before Theorem 7 (or in Section 1.1) that prepended $(N+1)$-tuple notation $(p_0, p_1, \dots, p_N)$ sets $p_0 = 0$, and use $\tau$ consistently throughout the displayed tuples (or explicitly note the binary encoding $1 \equiv \tau$).

### Finding 3 — `MINOR`: Secondary rational-envelope helper `f_abs_hi` in Check 04 omits an explicit `check(t_hi < Fraction(4, 5) ** 2, ...)` guard
- **Location:** [verify.py](../verify.py#L1389-L1403) (Check 04, conservative rational-envelope check for $S_{h,j} < 4$)
- **Explanation:** In Check 04, lines [1368-L1386](../verify.py#L1368-L1386) already compute all four absolute-term Frobenius sums $S_{h,j}$ *exactly* in $\mathbb{Q}(\sqrt{t})$ (`S_{h,h} == 1`, `S_{h,j} == (4 - 4t)/5 < 1` for $h \neq j$, all `< 4`), so the mathematical certification does not depend on the secondary rational-envelope block at lines [1388-L1415](../verify.py#L1388-L1415). Within that secondary block, line [1390](../verify.py#L1390) explicitly checks `55/89 < t < 89/144` (`t_lo, t_hi`), and line [1403](../verify.py#L1403) upper-bounds $u = \sqrt{t}$ by `Fraction(4, 5)` without an explicit `check(t_hi < Fraction(4, 5) ** 2, ...)` assertion. The inequality $89/144 < 16/25$ holds ($2225 < 2304$), so the bound is sound, but adding the one-line check makes the secondary rational-envelope chain completely self-certifying.
- **Recommended fix:** Add `check(t_hi < Fraction(4, 5) ** 2, "u = sqrt(t) < 4/5")` immediately after [verify.py](../verify.py#L1390).

### Finding 4 — `NOTE`: Independent full AST & import audit confirms zero-float semantics in the inspected `verify.py`
- **Location:** [verify.py](../verify.py#L17-L120) and all 66 `**` call sites across the file.
- **Details:** Independent AST inspection beyond the script's built-in `_run_ast_safeguard()` confirmed:
  - Imports are strictly pure-stdlib exact primitives: `ast`, `time` (only `time.monotonic_ns()` returning `int`), `fractions.Fraction`, `itertools.permutations`, `math.comb`, `math.gcd`.
  - Zero `BinOp(Div)` or `AugAssign(Div)` operators; zero `float`/`complex` literals or calls; zero `pow()` calls; zero `from_float`/`sqrt`/`exp`/`log`/`sin`/`cos` attribute calls; zero `assert` statements.
  - All `66` `BinOp(Pow)` sites in `verify.py` were inspected individually and have provably nonnegative integer exponents (either positive integer literals or bounded nonnegative integers such as `2*(m_val - 1) >= 10`, `4 - _perm_cycle_count(rho) >= 0`, `2*k_val - np - nm >= 0`, `k_ord - 1 >= 1`).
  - The manuscript ([manuscript.tex](../manuscript.tex#L858)) and [README.md](../README.md#L12) accurately caveat that syntactic AST screening alone cannot certify semantic zero-float execution for arbitrary future edits.

### Finding 5 — `NOTE`: Post-Three-Lens release-assembly metadata checklist items (intentionally deferred in frozen snapshot)
- **Locations:** [README.md](../README.md#L57), [CITATION.cff](../CITATION.cff#L10-L17), [.zenodo.json](../.zenodo.json#L110)
- **Details:** Per governance rules, the final v2.0.0 version Zenodo DOI and review-evidence bundle (`review.md`, `review-evidence.json`, `reviews/`) are populated strictly at release assembly. At assembly time, ensure: (i) [README.md](../README.md#L57) (`pending independent Three-Lens certification`) is updated to link the final review evidence and v2.0.0 version DOI, (ii) [CITATION.cff](../CITATION.cff) records the minted v2.0.0 version DOI alongside the concept DOI `10.5281/zenodo.25362435`, and (iii) GitHub tag `v2.0.0` is pushed so [.zenodo.json](../.zenodo.json#L110) (`https://github.com/Quantyra/fibonacci-anyon-k-designs/tree/v2.0.0`) resolves cleanly.

---

## 5. Verification Scope, Executed Operations, and Exact Evidence

### 5.1 Frozen Inventory & Immutability Verification (Pre- and Post-Execution)
All 8 files in `<FROZEN_SNAPSHOT>` matched their expected SHA-256 hashes both **before** and **after** all tool runs, with exact entry count `8` (zero stray files, zero `__pycache__`, zero edits, zero git writes):

| File | Size (bytes) | Verified SHA-256 (Pre & Post Identical) |
|---|---:|---|
| [.zenodo.json](../.zenodo.json) | 9,899 | `da4fed75b997a57cdfb55fd2c062469fd2fadffbafa2f082fe5bcecd01aecda9` |
| [CITATION.cff](../CITATION.cff) | 1,871 | `f21441153c7dd5f98b9cbb4b1a5a66bb3f86537238c1d2f74d1c7cfa97a97100` |
| [LICENSE](../LICENSE) | 18,656 | `9e5f1b3c610b9c2da5c313bf81d577a7d1acec686bdb0384edefa6df0f90cd94` |
| [README.md](../README.md) | 21,357 | `e3e09bf256c9520a2ded940523bcf2e480e6fab5fede84d84e648832da66e823` |
| [lean-certification-plan.md](../lean-certification-plan.md) | 15,554 | `edf4e9940d611becdc8cb0b5bccd079e1ef265cb739121c747a8f1b86dd6866c` |
| [manuscript.pdf](../manuscript.pdf) | 408,678 | `8a8f972e0c49ecb0deebc155b60eea56e76c9b62e70357bbed45a71f3e916d48` |
| [manuscript.tex](../manuscript.tex) | 182,166 | `040de9b4f9332533365e4ae92b6261bae171519747767b953e14e5f1fb7c6acf` |
| [verify.py](../verify.py) | 186,536 | `0078a3d2cfafd6b5b728847598580e43f2d134fb182230f1638e1a368fc53513` |

### 5.2 Live Exact Python Verification (`verify.py`)
- **Environment:** `Python 3.14.10` (Windows, pure standard library, `PYTHONDONTWRITEBYTECODE=1`)
- **Run 1 (optimized mode, required):**
  - **Command:** `python -O -u -B -W error verify.py` (working directory: frozen copy)
  - **Exit code:** `0`
  - **Wall runtime:** `47.439s` (`47439 ms`; internal suite timer `46.452s`)
  - **Key stdout:**
    ```text
    PASS Check 01 [Thm 1a FLW-free SU generation] (0.094s): B_3 minpoly x^2-4x-1=0; B_4 su(3) dim=8 (diag ctrl=3); M=5,6 single-unit double commutator
    PASS Check 02 [Thm 1b Cassini & B_4 16-sector gap] (6.336s): Cassini M=4..30 (30,75,200,520); B_4 Psi_30 cert; 16-sector B_4 gap in (1259/10000, 1260/10000)
    PASS Check 03 [Lem 1 64-case recoupling & Stirling] (0.299s): 64/64 recoupling in Z[u]; Stirling S_2..S_6; 2,142 colored splits (k=2..64); m_0=(23,25,26,38)
    PASS Check 04 [Thm 2 Overlap (O_k) & k=3 LDL^T] (17.925s): K^inf exact (all 4 (h,j)); CF<10^-3 at k=2,3,4,64; k=3 (6,6,6) 5,184 cross-checked, 6x6 C M C^T, 72x72 & 144x144 LDL^T + S_4 Gram
    PASS Check 05 [Thm 3a Z[u] base gap bound] (0.033s): F^2=I_2; sigma(F) Gram; B_4 k=1 H_4^(1) charpoly, N(c_23)>=1 & |sigma(c_23)|<=B_4^23; B_4 ranks; 224 dim pairs
    PASS Check 06 [Thm 3b & Cor 1 Halmos & brickwork DL] (0.337s): 2,016 block partitions; Halmos poly & s=3,4,5 LDL^T (K^2 >= 499/500 K, c=3/5 ctrl); B_4 DL <= 40/43; bisection 1/4 & 999/2000
    PASS Check 07 [Thm 4 Mixing, obstruction & PT] (0.343s): X=Pi_0/D_0-Pi_tau/D_tau obstruction; 38/38 rho(sigma_j^2) & U_j commutators; AM-GM; 455 Haar moments; N>=38 PZ+clamp
    PASS Check 08 [Thm 5ab All-cut contraction budgets] (0.027s): Haar k=2,3,4 & variance exact; large & small-cut e^{-64N} transfers; single-cycle braids & 8L+N-1 crossing budgets
    PASS Check 09 [Thm 5c Weighted separators & arch] (0.001s): 8D routed CS; phi*C chain (C=1,2); illustrative MPS/TTN/MERA/PEPS/3D separator counts; 4-qubit adaptive l1>600 witness
    PASS Check 10 [Prop 1 Three targeted counterexamples] (18.515s): (a) B_8,B_12,B_16 t^2!=t^4, 232,302 comp & N=6 comp-route ctrl; (b) Q(sqrt(t)) witnesses; (c) K_{1,20} & id/non-id star
    PASS Check 11 [Thm 6 & Cor 2 Cable-slide, Catalan & planar sep] (2.156s): mul-gen zeta_10 & V_6 braid rels; 76/76 OSR(J_A W_A|_c)=1 + SWAP ctrls (4,9,25); 34/34 N=10 ind-rk1 & I_34 ortho; 6,917 Catalan trees (N=2..10); T_Fib/path F_{m+1}
    PASS Check 12 [Thm 7 Planarity separation & Garside rainbow] (0.379s): N=6,8 braid-free pure-F vs routed & braided (2,5); N=8,12 whole-cup (1,0) ctrls; Garside Rainbow N=2..12 exact ranks (1,2,3,5,8,13)
    ALL 12/12 CHECKS PASSED (1125478 successful exact checks + 1 deliberately failing bootstrap sentinel, total 46.452s, AST floats/complex/calls/div/augdiv/assert/negpow=(0, 0, 0, 0, 0, 0, 0)).
    ```
- **Run 2 (standard mode, matching [README.md](../README.md#L38)):**
  - **Command:** `python -u -B -W error verify.py` (working directory: frozen copy)
  - **Exit code:** `0`
  - **Wall runtime:** `39.597s` (`39597 ms`; internal suite timer `39.053s`)
  - **Key stdout:** `ALL 12/12 CHECKS PASSED (1125478 successful exact checks + 1 deliberately failing bootstrap sentinel, total 39.053s, AST floats/complex/calls/div/augdiv/assert/negpow=(0, 0, 0, 0, 0, 0, 0)).`

### 5.3 Deterministic Isolated Tectonic PDF Rebuild
- **Tool:** `tectonic` (`Tectonic 0.17.0`)
- **Timestamp check:** `SOURCE_DATE_EPOCH=1797552000` verified as `2026-12-18T00:00:00+00:00` (matching PDF `/CreationDate (D:20261218000000-00'00')`).
- **Build 1 (default invocation in isolated external `$env:TEMP\tectonic_audit_<guid>`):**
  - **Command:** `$env:SOURCE_DATE_EPOCH='1797552000'; tectonic.exe manuscript.tex`
  - **Exit code:** `0` | **Wall runtime:** `5.460s` (`5460 ms`)
  - **Frozen SHA-256:** `8a8f972e0c49ecb0deebc155b60eea56e76c9b62e70357bbed45a71f3e916d48`
  - **Rebuilt SHA-256:** `8a8f972e0c49ecb0deebc155b60eea56e76c9b62e70357bbed45a71f3e916d48` (**EXACT BIT-FOR-BIT MATCH**, `408,678` bytes)
  - **Key output:** `note: Running TeX ...`, `note: Rerunning TeX because "manuscript.aux" changed ...`, `note: Running xdvipdfmx ...`, `note: Writing 'manuscript.pdf' (399.099609375 KiB)` (with one benign Windows fontconfig notice `Fontconfig error: Cannot load default config file: No such file: (null)`).
- **Build 2 (full TeX `.log` audit via `--keep-logs` in separate external temp dir):**
  - **Exit code:** `0` | **SHA-256 match:** `True`
  - **Pages:** `Output written on manuscript.xdv (37 pages, 342056 bytes).`
  - **TeX/LaTeX warnings/overfull/underfull/undefined refs:** **`0`** (the sole regex match in `manuscript.log` was the standard `infwarerr` package banner line `Package: infwarerr 2019/12/03 v1.5 Providing info/warning/error messages (HO)`).
  - Temporary build directories were removed cleanly after verification.

### 5.4 Encoding Hygiene, Metadata Consistency, and Raw + Decompressed PDF Leak Scan
- **Encoding & newline hygiene across all 7 text files:**
  - `.zenodo.json`, `CITATION.cff`, `LICENSE`, `README.md`, `lean-certification-plan.md`, `manuscript.tex`, `verify.py`: all `utf8=True`, `bom=False`, `crlf=False`, `cr=False`, `ends_lf=True`, `ends_2lf=False`, `trailing_ws=0`.
  - Non-ASCII inventory: `0` in `.zenodo.json`, `CITATION.cff`, `lean-certification-plan.md`, `manuscript.tex`; curly quotes `“”` in official CC BY 4.0 `LICENSE`; `·–—` in `README.md`; em-dash `—` in `verify.py` header comments (safe since `_run_ast_safeguard` opens `__file__` with explicit `encoding="utf-8"`).
- **Metadata & cross-reference integrity:**
  - Exact title string matches identically across `manuscript.tex` (`pdftitle`), `.zenodo.json` (`title`), `CITATION.cff` (`title` and `preferred-citation.title`), and `README.md` (H1).
  - `.zenodo.json` parses cleanly as valid JSON with zero unescaped HTML `<`/`>`/`&` inside `description`; all 14 arXiv/Zenodo references in `manuscript.tex` appear in `.zenodo.json` `related_identifiers` (alongside `isNewVersionOf`, `isVersionOf`, and `isSupplementedBy`).
  - `manuscript.tex`: `57` `\label`s (0 duplicates), `0` undefined `\ref`/`\eqref`, `16` `\bibitem`s (`16/16` cited, `0` undefined `\cite`, `0` uncited).
- **Leak scan (all 7 text files + raw `manuscript.pdf` + all `99/99` FlateDecode-decompressed PDF streams):**
  - **0** local path, username, credential, secret, AI-model/tool, or internal-workspace leaks across all text files, raw PDF bytes, and all `99` decompressed PDF streams (the single raw-PDF `tBD` match is a random 3-byte sequence inside compressed zlib stream bytes; the single `Three-Lens` hit in [README.md](../README.md#L57) is the intentional public frozen-snapshot disclosure).
  - PDF metadata verified from decompressed object streams: `37` `/Type /Page` objects, `/Author` = `Daniel Fredriksen`, `/Creator` = `LaTeX with hyperref`, `/Producer` = `xdvipdfmx (0.1)`, `/CreationDate` = `D:20261218000000-00'00'`, and exactly `17` clean public `/URI` links (`13` arXiv, `3` Zenodo DOIs, `1` ORCID).

### 5.5 Mathematical & Code-Fidelity Spot-Checks Performed
- **v2.0.0 upgrades (Section 5.1, Theorems 6–7, Corollary 2, Checks 11–12):** Verified chirality consistency of $c_{L,A}$ and $c_{A,R}$ in Cable-Slide Naturality (Theorem 6(1)), exact right-to-left vs. procedural left-to-right ordering of $W_{\mathrm{cyc}}$, $U_5 U_3$ (commuting), and $\Delta_{A^c}$ in Theorem 7(2) vs. `delta_r` in [verify.py](../verify.py#L4050-L4056), three-residue modulo-3 Catalan Centroid-Edge walk proof (Theorem 6(2)), $k=0$ singleton channel and $F_{|\mathbf{b}|_\tau+1} \le F_{m+1}$ bound with explicit conditional hypotheses (i)–(iv) and non-outerplanar $3\times 3$ / non-planar $d \ge 3$ caveats (Theorem 6(3)), crossed tree-edge counts $m \in \{1, 3, 2, 3, 1\}$ on the balanced $N = 8$ tree, and exact `_expand_tree_basis_state_e` / `_expand_tree_basis_state_q5` associator recursions.
- **Preserved v1.0.0 results (Theorems 1–5, Lemmas 1–2, Corollary 1, Proposition 1, Checks 01–10):** Verified AJL phase conversion $\rho(\sigma_j) = -\rho_A(\sigma_j)$ and `e2_mat` algebra, Theorem 1 Lie-algebra double-commutator signs and Cassini determinant character $\zeta^{-2q(-1)^M}$, Theorem 2 $e^{BC}$ bra index alignment and Binet identity $\phi^{-1}/\sqrt{5} = (1+\phi^2)^{-1}$, Theorem 3(1) non-real Galois embedding algebraic multiplicity of $0$ (`c_r != 0` and field-homomorphism invariance ruling out extra zero-root inflation under $\sigma_\pm$) and Check 05 $\mathbb{Z}[t]$ conjugate/norm formulas, Theorem 4(2) finite-$N \ge 38$ Paley--Zygmund margin, and Theorem 5(2) large-cut/small-cut Hilbert--Schmidt design-transfer bounds.

### 5.6 Limitations (Scope Not Performed by This Lens)
- **External primary-literature full-text verification** (checking exact theorem/equation numbers inside external papers such as Mann--Bremner, FLW, AJL, BHH, AAV, KFM, Pfeifer et al., Singh et al., Nobbe) was intentionally **not** performed by this lens (assigned to the Grok primary-literature lens; no external network requests were made).
- **Lean 4 formal verification** was not performed (`formal_coverage = 0`, as explicitly disclosed in [lean-certification-plan.md](../lean-certification-plan.md)).
- **Visual page-by-page raster inspection** of all 37 rendered PDF pages was not performed; layout health was verified programmatically via Tectonic's `.log` (`0` Overfull/Underfull hbox/vbox warnings, `0` font/hyperref warnings) and PDF object-stream inspection.
