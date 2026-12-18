# Provider-Native Three-Lens Review & Verification Evidence (`v1.0.0`)

This preprint is an informal AI-assisted mathematical manuscript with executable pure-Python checks. Agent review is **not** independent human peer review, Lean formalization, or global novelty certification. **Ordinary $\mathrm{BPP}$ versus $\mathrm{BQP}$ remains strictly open.**

## Review Panel & Final Verdicts

Following initial Codex `gpt-6.3-astra` draft review (round-04 GO-WITH-NOTES (0 blocker, 0 major, 8 minor)), all three independent provider-native lenses reviewed the **exact same frozen mathematical snapshot** commit `c15794a400e72cf6b3351f6c31c7ebd7358e28c8` (deterministic PDF SHA-256 `C19AB1253C0EA744C8059D38A7DAD5203E360C118DF49893D57CB96BC0E3DEA6`, `0` Tectonic warnings). All seven core mathematical, verification, PDF, Lean-plan, and repository-config files (`manuscript.tex`, `manuscript.pdf`, `verify.py`, `lean-certification-plan.md`, `LICENSE`, `.gitignore`, `.gitattributes`) remain byte-for-byte identical to the certified frozen mathematical snapshot `c15794a400e7`; after final review, only [`review.md`](review.md), [`review-evidence.json`](review-evidence.json), [`reviews/`](reviews/), and the `v1.0.0` version/DOI metadata fields in `CITATION.cff`, `.zenodo.json`, and `README.md` (Zenodo DOI [`10.5281/zenodo.25362436`](https://doi.org/10.5281/zenodo.25362436), concept DOI `10.5281/zenodo.25362435`) were updated for public release.

| Lens | Model / Tool | Snapshot Covered | Verdict | Report |
| --- | --- | --- | --- | --- |
| Execution, Reproducibility & Packaging Hygiene (live `python -O -u -B -W error verify.py` + isolated Tectonic rebuild) | AGY `gemini-4-neon-xhigh` | Exact final snapshot (`c15794a400e7`) | **`GO-WITH-NOTES`** (0 blocker, 0 major, 3 minor) | [`reviews/agy-round-04.md`](reviews/agy-round-04.md) |
| Proofs & Quantifiers (line-by-line mathematical audit) | Anthropic Claude Fable 5.2 (`claude-fable-5-2`) | Exact final snapshot (`c15794a400e7`) | **`GO-WITH-NOTES`** (0 blocker, 0 major, 9 minor) | [`reviews/fable-round-04.md`](reviews/fable-round-04.md) |
| Adversarial Scope & Primary Literature (web-verified citations) | Grok 4.7 (`grok-4.7`) | Exact final snapshot (`c15794a400e7`) | **`GO-WITH-NOTES`** (0 blocker, 0 major, 0 minor) | [`reviews/grok-round-04.md`](reviews/grok-round-04.md) |

## Preserved Reports & Provenance

The final-round provider-native reports are preserved verbatim (with only local machine paths redacted) under [`reviews/`](reviews/). Exact SHA-256 hashes of the frozen source files, prompts, original reports, and public redacted reports, together with invocation timestamps and native model-usage metadata, are recorded in [`review-evidence.json`](review-evidence.json).

## Non-Claims & Scope Boundaries

- Ordinary $\mathrm{BPP}$ versus $\mathrm{BQP}$ remains strictly open.
- No Lean formalization (`formal_coverage = 0`), external human peer review, or global novelty certificate is claimed.
