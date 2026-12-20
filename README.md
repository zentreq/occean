<div align="center">

# OCCEAN

**Open firmware · Experimental DSP · Reimagined instruments**

*Creativity without boundaries.*

</div>

OCCEAN explores the creative potential of affordable electronic music hardware through open-source firmware, high-quality digital signal processing and shared knowledge. The double **CC** represents the Creative Commons philosophy.

## Status

Early development. Reviewed experimental PlayLoop BT packages for the original M-VAVE FM-1 are available as individual native-format assets on [GitHub Releases](https://github.com/zentreq/occean/releases), with checksums, compatibility metadata and license notices. These are an archive of third-party firmware and selected contributions; the proposed OCCEAN personalities below remain unreleased. Hardware results and limitations are stated per asset, including unverified PCB revisions. See the [FM-1 collection](releases/fm1-import/README.md) and [firmware release policy](docs/firmware-releases.md).

A [Pocket AMP firmware 011 backup-validation record](docs/pocket-amp-011-validation.md) documents one unit's verified readout and observed flash geometry. It does not establish firmware-installation or recovery support.

## Direction

| Project | Focus |
| --- | --- |
| ETHER | Stereo reverb and spatial processing |
| HEAT | Dynamics, saturation and colour |
| GRAIN | Granular processing and sampling |
| TIME | Delay, tape-inspired effects and modulation |
| MOTION | Sequencing and performance control |
| FORM | Experimental synthesis |
| SDK | Portable DSP interfaces and hardware abstraction |

These are proposed projects, not released features. The initial focus is a portable audio foundation, reliable hardware recovery and measured audio quality.

## Principles

The [ZenTreq standard](docs/standard.md) explains how to apply the Last Bull to design, code, research and releases.

**Keep the essence. Remove the rest.** Inspired by Picasso's progressive simplification of the bull, OCCEAN treats simplicity as a process of refinement: every revision should make what matters more apparent. Preserve musical expression, sound quality, reliability and accessibility; question every unnecessary control, mode, dependency and process. Fewer features or buttons are not the goal — a clearer, more capable instrument is. Never remove the safeguards that make experimentation trustworthy.

- Prioritise sound quality, stability and musical usability.
- Extend the useful life of existing hardware.
- Separate reusable audio algorithms from device-specific code.
- Publish reproducible tests, documented limitations and safe installation instructions.
- Respect upstream licenses and the rights of hardware manufacturers and creators.

OCCEAN is independent and is not affiliated with any hardware manufacturer. Experimental firmware can render devices unusable. Do not install unvalidated firmware.


## Repository layout

- [firmware/](firmware/) — proposed firmware personalities
- [dsp/](dsp/) — reusable algorithms
- [boards/](boards/) and [sdk/](sdk/) — hardware abstraction
- [tools/](tools/), [editor/](editor/) and [simulator/](simulator/) — development and user tools
- [hardware/](hardware/), [tests/](tests/) and [docs/](docs/) — design, verification and documentation

## Community

[Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Security](SECURITY.md) · [Licensing](LICENSE.md)

Original software defaults to MIT; original documentation uses CC BY 4.0. See the licensing policy for hardware, artwork and MPL-covered software. Third-party rights remain in effect.
