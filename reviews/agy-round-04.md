# Independent Prepublication Review — Resources and Reproducibility Lens (AGY)

- **Paper slug:** `fibonacci-anyon-k-designs`
- **Frozen candidate commit:** `c15794a400e72cf6b3351f6c31c7ebd7358e28c8`
- **Immutable frozen directory:** `<FROZEN_SNAPSHOT>`
- **Review lens / round:** Resources and Reproducibility (`agy`, `round-04`)
- **Explicit verdict:** **`GO-WITH-NOTES`**
- **Severity tally:** `BLOCKER: 0 | MAJOR: 0 | MINOR: 3`

---

## Executive Summary

All ten tracked files in the frozen candidate directory match the release SHA-256 manifest bit-for-bit, pass strict UTF-8 no-BOM / LF-only / single-trailing-newline hygiene, and pass raw plus FlateDecode-decompressed PDF leak scanning with zero leaks. The standalone pure-stdlib exact verifier [verify.py](../verify.py) passes all 10/10 verification modules (`1,114,155` exact check invocations, zero `float`/`complex` literals, zero `assert` statements, zero true-division-on-`int` operations) with exit code `0` under both optimized (`-O`) and standard modes on Python 3.14.10. Isolated deterministic Tectonic 0.17.0 rebuild of [manuscript.tex](../manuscript.tex) with `SOURCE_DATE_EPOCH=1797465600` reproduces the frozen 29-page [manuscript.pdf](../manuscript.pdf) bit-for-bit (`c19ab1253c0ea744c8059d38a7dad5203e360c118df49893d57cb96bc0e3dea6`) with zero LaTeX/hyperref/box warnings on the converged pass.

Mathematical statements, exact finite certificates, bibliography entries, metadata files ([README.md](../README.md), [CITATION.cff](../CITATION.cff), [.zenodo.json](../.zenodo.json), [lean-certification-plan.md](../lean-certification-plan.md)), and explicit non-claims (ordinary $\mathrm{BPP}$ vs. $\mathrm{BQP}$ remains strictly open; informal AI-assisted preprint with `formal_coverage = 0`; no full-space $\mathrm{U}(F_{N-1}+F_N)$ design; doubly exponentially conservative explicit lower bound $B_*^{-4d_*}$; unconditional prefix-MPS vs. conditional routed-cut tensor-network obstructions) are mutually consistent across the package. Only three non-blocking `MINOR` hardening/clarity items and three release-checklist `NOTE`s remain.

---

## Numbered Findings

### Finding 1 — `MINOR`: `verify.py` Check 02 and Check 06 do not explicitly assert `P_H^2 == P_H` and `H_4 P_H == 0` prior to `LDL^T` gap certificates
- **Reference:** [verify.py](../verify.py#L1130-L1142) (Check 02, $B_4$, $k=2$, 16 sectors) and [verify.py](../verify.py#L2226-L2264) (Check 06, $B_4$, $k=1$).
- **Explanation:** In Check 02, the script verifies $P_g^2 = P_g = P_g^\top$ for each generator and certifies $H_4^{(2)} - \frac{1259}{10000}(I - P_H) \succeq 0$ with rank $n_{\mathrm{dim}} - \mathrm{exp\_k}$ via `_q5_ldlt_psd`, while in Check 06 it certifies $H_4^{(1)} - \frac{3}{10}(I - P_{\mathrm{Haar}}) \succeq 0$ with rank $23$. However, neither module explicitly checks inside `verify.py` that the analytically assembled Haar projector satisfies $P_H^2 = P_H$ and $H_4 P_H = 0$ (which is what turns $\dim\ker(H_4 - \gamma_{\mathrm{lo}}(I - P_H)) = \operatorname{rank}(P_H)$ into a completely self-contained certificate of both $\ker H_4 = \operatorname{im} P_H$ and $\Delta(H_4) > \gamma_{\mathrm{lo}}$). Independent read-only execution during this audit confirmed that `P_H^2 == P_H` and `H_4 @ P_H == 0` **do** hold identically across all 16 sectors of Check 02 and on $B_4$ ($k=1$) in Check 06 (as well as `D @ P_H == P_H`), so all published numbers and mathematical claims are valid; this is strictly a verifier defense-in-depth omission.
- **Recommended fix:** Add explicit exact matrix checks `ph @ ph == ph`, `h4 @ ph == 0`, and `Tr(ph) == exp_k` inside Check 02 (before line 1132) and Check 06 (before line 2244) in a future revision.

### Finding 2 — `MINOR`: Unreachable dead branch in `_q5_norm` and minor helper duplication in `verify.py`
- **Reference:** [verify.py](../verify.py#L126-L133) (`_q5_norm`), [verify.py](../verify.py#L643-L651) vs. [verify.py](../verify.py#L2275-L2283) (`_local_pair_charge` / `local_pair_charge`), and [verify.py](../verify.py#L1928-L1946) vs. [verify.py](../verify.py#L2197-L2222) (`build_b4_proj_k1_zu` / `build_b4_pj_k1`).
- **Explanation:** In `_q5_norm(a0, a1, a2, a3, d)`, lines 129–130 (`if a1 == 0 and a3 == 0: return _q5_norm_qt(a0, a2, d)`) already intercept the all-zero numerator case before lines 131–132 (`if a0 == 0 and a2 == 0 and a1 == 0 and a3 == 0: return _Q5_ZERO`), making lines 131–132 unreachable dead code. Separately, the local pair-charge lookup and $B_4$ ($k=1$) projector construction are duplicated across Check 05, Check 06, and Check 07 (with equivalent semantics). There is no correctness impact.
- **Recommended fix:** Delete the unreachable `if` at lines 131–132 of [verify.py](../verify.py#L131-L132) and optionally reuse `_local_pair_charge` and a shared $B_4$ $k=1$ projector helper in Checks 05–07 in any post-release cleanup.

### Finding 3 — `MINOR`: Compact notation overloading in Table 1 cell (`Phys. Gap`) and in the Check 05 summary (`B_4`)
- **Reference:** [manuscript.tex](../manuscript.tex#L667-L670) (Table 1, last row) and [manuscript.tex](../manuscript.tex#L388), [manuscript.tex](../manuscript.tex#L699).
- **Explanation:**
  1. In Table 1 (`L667`), the `Phys. Gap` cell reads `\textbf{$\Omega_k(1)$ (doubly exp.\ in $k$)}`. Although the caption (`L670`) and Remark 3 (`L415`) accurately clarify that only the *explicit lower bound* $B_*^{-4 d_*}$ is doubly exponentially *small* in $k$ (and no doubly exponential upper bound on $\Delta_*(k)$ is claimed), the abbreviated cell text omits both "lower bound" and "small".
  2. In `L388` (and `L699`), the symbol `B_4` is overloaded within the same sentence to denote both the 4-strand braid group $B_4$ (`a concrete B_4 (k=1) ... certificate`) and the numeric operator-norm ceiling $B_4 = 2048$ (`\|\sigma_\pm(H_4^{(1)})\|_F < B_4 = 2048`, `c_{23} \le B_4^{23}`). Meaning remains clear from context, but the reuse is avoidable.
- **Recommended fix:** In Table 1 (`L667`), write `\textbf{$\Omega_k(1)$ (explicit lb doubly exp.\ small in $k$)}`; in `L388` and `L699`, rename the $M=4, k=1$ numeric ceiling to $B_{*,4}^{(1)} = 2048$ (or $B_{\mathrm{norm}} = 2048$).

### Finding 4 — `NOTE`: Prepublication GitHub URLs and `v1.0.0` tag must resolve at release time
- **Reference:** [CITATION.cff](../CITATION.cff#L11-L12) and [.zenodo.json](../.zenodo.json#L82-L85).
- **Explanation:** Both metadata files point to `https://github.com/Quantyra/fibonacci-anyon-k-designs` (and `.zenodo.json` links `isSupplementedBy` to `/tree/v1.0.0`), dated `2026-12-17`. No network fetch was performed to verify remote publication state; ensure the public repository and `v1.0.0` Git tag exist before depositing on Zenodo.
- **Recommended fix:** Publish the repository and create tag `v1.0.0` prior to Zenodo publication so all `related_identifiers` resolve.

### Finding 5 — `NOTE`: Single-license CC-BY-4.0 coverage of `verify.py`
- **Reference:** [LICENSE](../LICENSE), [README.md](../README.md#L45-L47), [CITATION.cff](../CITATION.cff#L10), [.zenodo.json](../.zenodo.json#L13).
- **Explanation:** All package files, including [verify.py](../verify.py), are consistently licensed under CC BY 4.0 across all metadata files. While valid for a single-license preprint bundle, Creative Commons notes CC licenses are primarily intended for text/media rather than code.
- **Recommended fix:** Optional — keep uniform CC-BY-4.0 for simplicity, or explicitly dual-license `verify.py` (e.g., MIT/Apache-2.0) in a future version if downstream software reuse is anticipated.

### Finding 6 — `NOTE`: Benign host Fontconfig diagnostic during Tectonic invocation on Windows
- **Reference:** Isolated Tectonic rebuild output (`manuscript.tex` -> `manuscript.pdf`).
- **Explanation:** On this Windows host, `tectonic.exe` prints `Fontconfig error: Cannot load default config file: No such file: (null)` during TeX startup, outside TeX's log. The converged `manuscript.log` (438 lines) contains zero TeX/LaTeX/hyperref/box warnings and produces a bit-for-bit identical PDF (`c19ab1253c0ea744c8059d38a7dad5203e360c118df49893d57cb96bc0e3dea6`).
- **Recommended fix:** None required in the manuscript package (host Fontconfig environment artifact only).

---

## Verification Scope, Exact Operations Performed, and Evidence Log

### 1. Frozen Directory Inventory, SHA-256 Manifest, and Hygiene Audit
All 10 files in `<FROZEN_SNAPSHOT>` were read in full and verified before and after execution (`FROZEN_UNTOUCHED: True`, `FILE_COUNT: 10`, zero extra/missing files, zero subdirectories):

| File | Bytes | SHA-256 (verified match) | Hygiene (`UTF-8`, `BOM`, `CR`, `CRLF`, trailing `\n`) |
|---|---:|---|---|
| [.gitattributes](../.gitattributes) | 32 | `3131783d82f971e1a661deab7c0888410a6cdf225968b5a0989816e70a1878c6` | UTF-8, no BOM, 0 CR, 0 CRLF, single `\n` |
| [.gitignore](../.gitignore) | 37 | `b2c0e0e54979e75cc2929ab14d3cd72c06cdd84c0f781455889a54f0fa8ac9c6` | UTF-8, no BOM, 0 CR, 0 CRLF, single `\n` |
| [.zenodo.json](../.zenodo.json) | 7,063 | `84e2bed7178f5d3fa7488368bab77f4d8af26e9571fa347787da5a2f6291c8b4` | UTF-8, no BOM, 0 CR, 0 CRLF, single `\n`; valid JSON; 0 unescaped `<`/`>` in HTML description |
| [CITATION.cff](../CITATION.cff) | 1,341 | `6f5e6563930f0fd69db5ef3b82327303dc73703cc9173f05e54a8e7992efc299` | UTF-8, no BOM, 0 CR, 0 CRLF, single `\n`; CFF 1.2.0 fields inspected |
| [LICENSE](../LICENSE) | 18,656 | `9e5f1b3c610b9c2da5c313bf81d577a7d1acec686bdb0384edefa6df0f90cd94` | UTF-8, no BOM, 0 CR, 0 CRLF, single `\n` (standard CC-BY-4.0 text) |
| [README.md](../README.md) | 11,937 | `af21127f1a1aced3a8929242de214351f0d13551a5a972317f8964c94628c308` | UTF-8, no BOM, 0 CR, 0 CRLF, single `\n` |
| [lean-certification-plan.md](../lean-certification-plan.md) | 11,128 | `4849f8624c476f5833c27603715b563634b1c7ceecda38936e27ebbf7a2385dc` | UTF-8, no BOM, 0 CR, 0 CRLF, single `\n` |
| [manuscript.pdf](../manuscript.pdf) | 341,976 | `c19ab1253c0ea744c8059d38a7dad5203e360c118df49893d57cb96bc0e3dea6` | PDF 1.5, 29 pages (`letterpaper`), 90/90 FlateDecode streams decompressed cleanly |
| [manuscript.tex](../manuscript.tex) | 137,617 | `13ad0d15db2d53ac61852b2fb0a4334adf71c875fc401b75e7f967d8b727aa01` | UTF-8 (pure ASCII), no BOM, 0 CR, 0 CRLF, single `\n`; 0 undefined refs/cites; 13/13 bibitems cited |
| [verify.py](../verify.py) | 140,466 | `41ce2afddb6df4aaec508456a007e56fdcf289ad7f51d9c01dc1266b7c0a4f5e` | UTF-8 (em-dash `—` in comments only), no BOM, 0 CR, 0 CRLF, single `\n` |

### 2. Leak Scan (Text Files + Raw PDF + Decompressed PDF Streams)
- Scanned all 9 tracked text files, raw [manuscript.pdf](../manuscript.pdf) bytes, non-stream PDF objects, and all **90/90** `zlib`-decompressed `/FlateDecode` streams (including compressed `/ObjStm` object streams) for local Windows/Unix paths, usernames, tool/workspace paths, internal review/round labels, model/agent names, commit hashes, email addresses, and `TODO`/`FIXME`/`XXX`/`HACK` markers.
- **Result:** **0 leaks** across all files and PDF streams. (Only benign matches of Python's `frozenset` built-in in `verify.py`.)
- Decoded PDF metadata from compressed object streams: `/Type/Pages/Count 29`, `/Creator(LaTeX with hyperref)`, `/Producer(xdvipdfmx (0.1))`, `/CreationDate(D:20261217000000-00'00')`, UTF-16BE `/Title` and `/Author` (`Daniel Fredriksen`) match `manuscript.tex` exactly, and all 12 embedded `/URI` links match the ORCID and bibliography URLs exactly.

### 3. Exact Python Verification (`verify.py`)
- **AST audit:** `Asserts: []`, `Float/complex literals: []`, `Suspect calls: []`, stdlib-only imports (`time`, `fractions.Fraction`, `itertools.permutations`, `math.comb`, `math.gcd`). All 20 true-division (`/`) operations involve `Fraction` operands, and all 66 exponentiation (`**`) operations involve `Fraction` or nonnegative integer exponents.
- **Run 1 (optimized mode, required):**
  - Command: `python -O -u -B -W error verify.py` (CWD: frozen directory, Python `3.14.10`)
  - Exit code: `0` | Internal runtime: `78.435s` | Wall runtime: `78.808s`
  - Key stdout lines:
    - `PASS Check 01 [Thm 1a FLW-free SU generation] (0.098s): B_3 minpoly x^2-4x-1=0; B_4 su(3) dim=8 (diag ctrl=3); M=5,6 single-unit double commutator`
    - `PASS Check 02 [Thm 1b Cassini & B_4 16-sector gap] (7.940s): Cassini M=4..30 (30,75,200,520); B_4 Psi_30 cert; 16-sector B_4 gap in (1259/10000, 1260/10000)`
    - `PASS Check 03 [Lem 1 64-case recoupling & Stirling] (0.582s): 64/64 recoupling in Z[u]; Stirling S_2..S_6; 2,142 colored splits (k=2..64); m_0=(23,25,26,38)`
    - `PASS Check 04 [Thm 2 Overlap (O_k) & k=3 LDL^T] (38.910s): K^inf exact (all 4 (h,j)); CF<10^-3 at k=2,3,4,64; k=3 (6,6,6) 5,184 cross-checked, 6x6 C M C^T, 72x72 & 144x144 LDL^T + S_4 Gram`
    - `PASS Check 05 [Thm 3a Z[u] base gap bound] (0.159s): F^2=I_2; sigma(F) Gram; B_4 k=1 H_4^(1) charpoly, N(c_23)>=1 & |sigma(c_23)|<=B_4^23; B_4 ranks; 224 dim pairs`
    - `PASS Check 06 [Thm 3b & Cor 1 Halmos & brickwork DL] (1.515s): 2,016 block partitions; Halmos poly & s=3,4,5 LDL^T (K^2 >= 499/500 K, c=3/5 ctrl); B_4 DL <= 40/43; bisection 1/4 & 999/2000`
    - `PASS Check 07 [Thm 4 Mixing, obstruction & PT] (1.540s): X=Pi_0/D_0-Pi_tau/D_tau obstruction; 38/38 rho(sigma_j^2) & U_j commutators; AM-GM; 455 Haar moments; N>=38 PZ+clamp`
    - `PASS Check 08 [Thm 5ab All-cut contraction budgets] (0.105s): Haar k=2,3,4 & variance exact; large & small-cut e^{-64N} transfers; single-cycle connected braids`
    - `PASS Check 09 [Thm 5c Weighted separators & arch] (0.005s): 8D routed CS; phi*C chain (C=1,2); illustrative MPS/TTN/MERA/PEPS/3D separator counts; 4-qubit adaptive l1>600 witness`
    - `PASS Check 10 [Prop 1 Three targeted counterexamples] (27.576s): (a) B_8,B_12,B_16 t^2!=t^4, 232,302 comp & N=6 comp-route ctrl; (b) Q(sqrt(t)) witnesses; (c) K_{1,20} & id/non-id star`
    - `ALL 10/10 CHECKS PASSED (1114155 exact check invocations, total 78.435s, zero floats).`
- **Run 2 (standard mode, matching README):**
  - Command: `python -u -B -W error verify.py` (CWD: frozen directory, Python `3.14.10`)
  - Exit code: `0` | Internal runtime: `78.306s` | Wall runtime: `78.939s`
  - Final line: `ALL 10/10 CHECKS PASSED (1114155 exact check invocations, total 78.306s, zero floats).`
- **Supplemental read-only verification:** Independently verified `CHECK02_ALL16_PH_IDEMPOTENT: True`, `CHECK02_ALL16_H4_PH_ZERO: True`, `CHECK06_PH_IDEMPOTENT: True`, `CHECK06_H4_PH_ZERO: True`, and `CHECK06_D_PH_EQ_PH: True` without modifying any frozen file.

### 4. Isolated Deterministic Tectonic PDF Rebuild
- **Command:** Copied `manuscript.tex` into external scratch directories, set `SOURCE_DATE_EPOCH=1797465600` (`2026-12-17T00:00:00+00:00`), and executed:
  - `tectonic --print manuscript.tex` (`Tectonic 0.17.0`, wall `9.833s`, exit code `0`)
  - `tectonic --keep-logs manuscript.tex` (exit code `0`)
- **Bit-for-bit comparison:**
  - Rebuilt PDF: `341,976` bytes, SHA-256 `c19ab1253c0ea744c8059d38a7dad5203e360c118df49893d57cb96bc0e3dea6`
  - Frozen PDF: `341,976` bytes, SHA-256 `c19ab1253c0ea744c8059d38a7dad5203e360c118df49893d57cb96bc0e3dea6`
  - **`BIT_FOR_BIT_MATCH=True`**
- **Log inspection:** Read all 438 lines of the converged `manuscript.log`: **0 LaTeX warnings, 0 hyperref warnings, 0 Overfull/Underfull hbox/vbox diagnostics, 0 undefined references/citations, 29 pages**.

### 5. Mathematical & Scope Audit Highlights
Verified line-by-line across [manuscript.tex](../manuscript.tex) and [verify.py](../verify.py):
- Charge-preserving target $G_N = \mathrm{U}(F_{N-1}) \times \mathrm{U}(F_N)$, irreducible sector restrictions, AJL $A_4$-folding and $\rho(\sigma_j) = -\rho_A(\sigma_j)$ conversion, and first-moment full-space obstruction $X = \Pi_0/D_0 - \Pi_\tau/D_\tau$ (eq. `(3)`, Check 07).
- FLW-free closure $\overline{\rho(\Gamma_M)}^\circ = \mathrm{SU}(F_{M-1}) \times \mathrm{SU}(F_M)$ (not raw $\Gamma_M \le \mathrm{SU}$) and exact Cassini threshold $k < 5 F_{M-1} F_M$ ($30$ on $B_4$, $75 > 64$ on $B_5$; Theorem 1, Checks 01–02).
- 64-case recoupling identity, Weierstrass--Gershgorin bound, colored Schur--Weyl spanning (Lemmas 1–2), bijective formal synthesis $T$, zero permutation mismatch, $S_{h,j} \le 1$, and $\|P_{AB}^{(k)}P_{BC}^{(k)} - P_{ABC}^{(k)}\|_{\mathrm{op}} < 10^{-3}$ for $|A|,|B|,|C| \ge m_0(k)$ (Theorem 2, Checks 03–04).
- Exact $\mathbb{Z}[u]$ integrality, non-real Galois Frobenius norm $\|\sigma_\pm(F)\|_F^2 = 2\phi^3 < 9 < 16$, embedding-invariant rank bound $\Delta_*(k) \ge B_*^{-4d_*}$, and Halmos anticommutator lift $\Delta(H_N^{(k)}) \ge \frac{499}{1000}\Delta_*(k) = \Omega_k(1)$ (Theorem 3, Checks 05–06).
- Separated physical gap $\Delta(H)$ vs. walk mixing gap $g(M; P) = \Theta_k(1/N)$, sharp $\Theta_{k,c}(N^2)$ sequential step mixing, direct 5-line brickwork detectability-lemma proof $\|D_N^{(k)} - P_N^{(k)}\|_{\mathrm{op}} \le (1 + \Delta/4)^{-1/2}$, and exact finite-$N \ge 38$ positive-part Paley--Zygmund bound implying $\Pr[Z \ge 1/2] > 1/8$ (Theorem 4, Corollary 1, Checks 06–07).
- All-$(2^N-2)$-cut contraction under canonical smaller-side-first route $\Sigma_A = R_{S(A)}$, unconditional natural-order prefix-MPS lower bound vs. conditional same-separator routed-factorization lower bounds (including Robertson--Seymour weighted balanced bag separation with $\beta = 1/3$ for $N \ge 2\Delta_{\mathrm{phys}}$), and all three targeted counterexamples including the cable-braid isotopy proof and $232{,}302$-entry routed-vacuum compression certification plus $N=6$ complementary-routing regression (Theorem 5, Proposition 1, Checks 08–10).

### 6. Operations Explicitly Not Performed & Limitations
- **Not performed:** No source files were edited, no git commands/writes were run, no external network/web fetches were performed (primary-literature PDF/arXiv verification is assigned to the Grok lens; GitHub `v1.0.0` URL resolution was not tested online), no PyYAML schema validator was available (`PyYAML` is not installed in the system Python environment, so `CITATION.cff` was inspected manually), and no visual rendering/page-by-page raster inspection of `manuscript.pdf` was performed (layout quality was verified via the clean 0-warning/0-overfull-box Tectonic log and PDF object inspection).
- **Scope reminder:** This audit checks resources, exact computational reproducibility, packaging hygiene, and internal mathematical consistency; it is neither Lean 4 formal certification (`formal_coverage = 0`) nor external human peer review, and ordinary $\mathrm{BPP}$ versus $\mathrm{BQP}$ remains strictly open.
