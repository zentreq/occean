<div align="center">

# OCCEAN

**Open firmware · Experimental DSP · Reimagined instruments**

*Creativity without boundaries.*

</div>

OCCEAN explores the creative potential of affordable electronic music hardware through open-source firmware, high-quality digital signal processing and shared knowledge. The double **CC** represents the Creative Commons philosophy.

## What is available

- [FM-1 collection](releases/fm1-import/README.md) and [downloads](https://github.com/zentreq/occean/releases) · Reviewed experimental PlayLoop BT packages for the original M-VAVE FM-1. Each asset has checksums, licence notices and compatibility information. Check the exact PCB revision and [release policy](docs/firmware-releases.md) before considering installation.
- [Pocket AMP firmware 011](docs/pocket-amp-011-validation.md) · Readout and observed flash geometry from one unit. Installation and recovery remain unverified.
- [Tools and checks](tools/README.md) · Reproduce the repository checks and examine packaging. [Upstream sources and notices](third_party/README.md) stay with the reviewed inputs.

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

These instruments are proposals. Start with portable DSP and offline audio tests. Keep timing and parameter interfaces independent of board adapters. Record the exact board revision, pin mapping, recovery evidence and licence with each implementation. USB and MIDI editing, simulation and hardware design remain future work.

## Principles

The [ZenTreq standard](docs/standard.md) explains how to apply the Last Bull to design, code, research and releases.

**Keep the essence. Remove the rest.** Picasso’s eleven bull lithographs inspire the way we refine an instrument. Preserve sound, expression, access and recovery at every step.

OCCEAN is independent of hardware manufacturers. Experimental firmware can render devices unusable. Do not install unvalidated firmware.

## Community

[Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Security](SECURITY.md) · [Licensing](LICENSE.md)

Original software defaults to MIT; original documentation uses CC BY 4.0. See the licensing policy for hardware, artwork and MPL-covered software. Third-party rights remain in effect.
