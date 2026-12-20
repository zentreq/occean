# ZenTreq standard

**Keep the essence. Remove the rest.** This is the shared engineering and design standard for ZenTreq projects. Local interaction contracts, hardware constraints, licences and stricter safety rules still apply.

## The Last Bull

Name the task and what the user must keep. Try removing one burden at a time. Compare the same task before and after, including mistakes, time, access, recovery and, for instruments, what can be played. Restore anything whose loss makes the experience worse. Stop when the next cut would cost quality, safety, identity or expression.

## Design for use

- Keep performance controls within reach. Reveal less frequent settings in context, with clear focus, feedback and a way back. Preserve muscle memory, pickup, timing and independent parameters.
- Start with native controls. Support keyboard navigation and assistive technology. Check narrow and wide layouts, light and dark appearances and enlarged text. Keep status legible without colour.
- Use monochrome surfaces. Reserve colour for warnings, channel identities, artwork, product icons and non-interactive illustrations. Use licensed Univers or Next Pro where available, with a native fallback.
- Write concise British English. Use title case for actions, sentence case for other copy and the product's established spelling. Explain disabled actions and give a next step.
- For mask symbols, use a 23 × 23 pt SVG with artwork within 21 × 21 pt. Use 1 pt round strokes, optical alignment and outlines unless a fill carries meaning. Check at 1× and 2×.
- Show products at consistent scale in detailed, transparent 1000 × 1000 PNGs. Keep the whole silhouette and any subtle shadow in frame. Check both backgrounds. Apply the same care to manuals and diagrams.

## Project shape

Start at the README with purpose, status, a working first step and limitations. Link here from AGENTS.md and add only local constraints, checks and sources. Use relative links within the project. Record changes that affect users or compatibility in the existing release history.

Keep platform layouts and upstream trees intact. Use lowercase kebab-case for new portable names. Create directories only when needed. Prefer `src/`, `firmware/` or `hardware/` for implementation, `design/` and `docs/` for decisions and instructions, `tests/` for regressions, `scripts/` for automation and `tools/` for standalone utilities. Keep licensed dependencies in their native package system or a documented `vendor/` tree.

Follow the project's formatter and language conventions. Use explicit units, small interfaces and bounded error handling. Keep allocation, locks, blocking I/O and unbounded work out of real-time audio. Separate portable DSP from board I/O. Share an implementation once two users demonstrate the same contract, acceptable licence, compatible outputs and measured resource costs. Preserve presets, parameter IDs, stereo routing and timing.

## Research and provenance

Index evidence by `vendors/<vendor>/<product>/` and cross-vendor methods under `shared/`. Link to stable original evidence. Distinguish references, hypotheses, reproducible experiments, confirmed observations and physical tests. Record source, revision, licence, modifications, checksums, hardware revision, method and uncertainty. Keep dumps, private captures, identifiers and restricted assets out of public history.

## Check a project

From an OCCEAN checkout run `python3 tools/check_public_tree.py --project ../project` against another local Git checkout. It checks the README, standard link, relative Markdown paths, direct action pins and common credential indicators in documents and workflows. It runs offline and skips project binaries. Review licences, product design and hardware evidence separately. The default command applies the full OCCEAN publication policy.

## Verification and release

- Use small reversible PRs. State what changed, the task compared, exact checks and remaining gaps. Never infer hardware support from a host test, a build or a related board.
- Keep public checks reproducible with public inputs and synthetic fixtures. Run private compilation on trusted private infrastructure. Never move private inputs into public runners, logs, caches, artefacts, symbols or history. GitHub bills a reusable workflow to its caller.
- Pin workflow actions to reviewed commits, verify downloads, commit applicable lockfiles and give jobs only the permissions they need. Disable persisted checkout credentials unless the step needs to push. Keep publication separate from verification.
- Report host tests, target builds, packaging and physical validation separately. Check identity, compatibility, backups, recovery and failure handling before any authorised write. Preserve independent confirmation and rollback.
- Record rights and attribution per source. Missing permission leaves material out of a release. Include checksums, supported and excluded variants and evidence for the exact artefacts. Follow the local release policy.

See GitHub's [billing rules](https://docs.github.com/en/billing/concepts/product-billing/github-actions) and [runner assignment for reusable workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations#how-reusable-workflows-use-runners).
