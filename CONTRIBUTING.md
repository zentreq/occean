# Contributing to OCCEAN

Thank you for helping explore new possibilities in music hardware.

Before submitting a contribution, read the [ZenTreq standard](docs/standard.md), [LICENSE.md](LICENSE.md) and our [code of conduct](CODE_OF_CONDUCT.md).

- Start with an issue for significant design changes. Make focused changes in a branch and submit a pull request.
- Submit only material you have the right to publish. Mark source files with SPDX identifiers; preserve all upstream notices, record exact dependency revisions and document modifications.
- Keep portable DSP separate from board-specific code. Avoid blocking I/O, allocation and unbounded work in real-time audio processing.
- Include test instructions, limitations and the exact device/firmware revision for hardware changes. Do not equate similar processors with compatible firmware.
- Never submit private research, proprietary update packages, raw device dumps, credentials, personal data or copyrighted third-party documents without permission.
- Do not claim hardware support or publish firmware images before validating recovery, installation, audio quality and real-time performance.

Use [the publication checklist](docs/release-policy.md) for releases. For vulnerabilities, follow [SECURITY.md](SECURITY.md), not a public issue.
