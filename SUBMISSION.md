# QuadtreePaletteCodec — Evidence-Bound Image Compression

**Contribution type**

Builder → Intelligent Contracts

QuadtreePaletteCodec compresses a small grayscale raster under a caller-specified bit budget. The leader and validators independently download the complete commit-pinned PGM file, check its SHA-256, and normalize its dimensions and pixel values. Exact consensus covers the entire raster, which determines the resulting bitstream and reconstruction error.

The contract chooses which regions to split and which to represent with one grayscale value. It evaluates every permitted allocation of split bits, minimizing the sum of squared pixel errors. A public decoder reconstructs the output pixels from the resulting bitstream.

On a synthetic 4×4 raster the 37-bit encoding has a squared error of 7,500. The 65-bit encoding reproduces all 16 pixels exactly.

StudioNet finalized deployment and both encoding calls. The deployed source matched GitHub, and the public decoder reproduced the expected pixels for each bit budget. GenVM lint and four direct tests passed, including validator rejection of changed source bytes and exhaustive comparisons across 24 rasters.

[GitHub](https://github.com/Starling-spell/quadtree-palette-codec) · [StudioNet contract](https://explorer-studio.genlayer.com/address/0xF753549CB3bdf69b830bcF815D712819863323dD) · [Live verification](LIVE_PROOFS.md)
