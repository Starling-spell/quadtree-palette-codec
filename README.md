# QuadtreePaletteCodec

Encode a published grayscale raster with the lowest squared reconstruction error under a bit budget. `encode(coordinate, digest, budget)` fetches a commit-pinned P2 PGM file from GitHub. The leader and every validating node verify its SHA-256 and parse the complete pixel array. Exact consensus covers its dimensions and every normalized pixel. The agreed raster determines the encoding and its squared error. [GenLayer non-determinism](https://docs.genlayer.com/developers/intelligent-contracts/features/non-determinism)

The codec accepts square 2×2, 4×4, and 8×8 rasters with grayscale values from 0 to 255. A leaf uses a `0` bit followed by its eight-bit grayscale value. A split uses a `1` bit followed by the northwest, northeast, southwest, and southeast subtrees, in that order. Replacing a leaf with four leaves adds 28 bits. A dynamic program evaluates every permitted split allocation and chooses the lowest sum of squared pixel errors, preferring smaller payloads on ties and then the lexicographically first bit sequence. The result reports the payload as a bit string. Its bit count covers the codec payload.

`decode(side, bits)` reconstructs row-major pixels from a payload. On the synthetic 4×4 fixture, 37 bits produce a squared error of 7,500. At 65 bits the codec reconstructs every original pixel.

```sh
python -m pip install -r requirements-dev.txt
genvm-lint check contracts/QuadtreePaletteCodec.py
python -m pytest tests -q
```

[StudioNet contract](https://explorer-studio.genlayer.com/address/0xF753549CB3bdf69b830bcF815D712819863323dD) · [Live verification](LIVE_PROOFS.md) · [Submission](SUBMISSION.md)
