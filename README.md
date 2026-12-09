<div align="center">

# OCCEAN

**Open firmware · Experimental DSP · Reimagined instruments**

*Creativity without boundaries.*

</div>

OCCEAN explores the creative potential of affordable electronic music hardware through open-source firmware, high-quality digital signal processing and shared knowledge. The double **CC** represents the Creative Commons philosophy.

## Status

Early development. There are no installable OCCEAN firmware releases or validated device compatibility claims yet. This repository publishes reviewed original work and properly licensed dependencies only. Future installable firmware will be available as individual native-format assets on [GitHub Releases](https://github.com/zentreq/occean/releases), not only as ZIP bundles. See the [firmware release policy](docs/firmware-releases.md).

## Direction

| Project | Focus |
| --- | --- |
| ETHER | Stereo reverb and spatial processing |
| HEAT | Dynamics, saturation and coloration |
| GRAIN | Granular processing and sampling |
| TIME | Delay, tape-inspired effects and modulation |
| MOTION | Sequencing and performance control |
| FORM | Experimental synthesis |
| SDK | Portable DSP interfaces and hardware abstraction |

These are proposed projects, not released features. The initial focus is a portable audio foundation, reliable hardware recovery and measured audio quality.

## Principles

- Prioritize sound quality, stability and musical usability.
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
