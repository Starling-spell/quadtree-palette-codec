# StudioNet verification

Deployment and both encoding calls reached `FINALIZED` with `SUCCESS` and `MAJORITY_AGREE`. The deployed source matched commit `2d2139f522b17586e5074446aa4743e71ab38437`.

- [StudioNet contract](https://explorer-studio.genlayer.com/address/0xF753549CB3bdf69b830bcF815D712819863323dD) · [Deployment receipt](https://explorer-studio.genlayer.com/transactions/0x5cf4f34f581be2340574ac7a1f60f4f6878af570f1f0c88b3aeae2748bb97290)
- The 37-bit payload represents the four quadrants with grayscale values 25, 100, 200, and 255. Decoding yields a sum of squared pixel errors of 7,500. [37-bit receipt](https://explorer-studio.genlayer.com/transactions/0x45e8b04d17f2847fd50005c1e3a49ab1c88de5bfc665841bd3c66314a863f2eb)
- The 65-bit payload splits the first quadrant and reconstructs all 16 pixels exactly. [65-bit receipt](https://explorer-studio.genlayer.com/transactions/0x1ac47e6e0beed0616ba332453ef4cf58ce48e643449c5a32fbaf667699d98fea)

The proof records the exact payload, decoded pixel array, and validator receipt for each call. Run `node scripts/live.mjs --verify-only` to replay the checks through read-only RPC. [Pinned raster](https://github.com/Starling-spell/quadtree-palette-codec/blob/2d2139f522b17586e5074446aa4743e71ab38437/fixtures/four-blocks.pgm) · [Machine-readable results](PROOFS.json)
