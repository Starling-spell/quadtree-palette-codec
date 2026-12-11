# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
import hashlib
import re

from genlayer import *


PATH = re.compile(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+/[0-9a-f]{40}/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.pgm")
DIGEST = re.compile(r"[0-9a-f]{64}")
SIDES = (2, 4, 8)
MAX_BITS = 597


def parse_pgm(body):
    tokens = re.sub(rb"#[^\r\n]*", b" ", body).split()
    if len(tokens) < 4 or tokens[0] != b"P2" or any(
        not re.fullmatch(rb"[0-9]{1,3}", token) for token in tokens[1:]
    ):
        raise gl.vm.UserError("Expected an ASCII P2 grayscale raster")
    width, height, maximum, *pixels = map(int, tokens[1:])
    if width not in SIDES or height != width or maximum != 255:
        raise gl.vm.UserError("Expected a square raster with side 2, 4, or 8 and maxval 255")
    if len(pixels) != width * height or max(pixels) > 255:
        raise gl.vm.UserError("Invalid raster pixels")
    return [width, pixels]


def read_raster(url, digest):
    response = gl.nondet.web.get(url)
    body = response.body
    if response.status != 200 or body is None or not 1 <= len(body) <= 4096:
        raise gl.vm.UserError("Pinned raster unavailable or oversized")
    if hashlib.sha256(body).hexdigest() != digest:
        raise gl.vm.UserError("Pinned raster digest mismatch")
    return parse_pgm(body)


def quadrants(row, column, half):
    return ((row, column), (row, column + half), (row + half, column), (row + half, column + half))


def tree_options(pixels, stride, row, column, side, max_splits):
    region = [pixels[y * stride + x] for y in range(row, row + side) for x in range(column, column + side)]
    count = side * side
    gray = (2 * sum(region) + count - 1) // (2 * count)
    loss = sum((gray - pixel) ** 2 for pixel in region)
    options = {0: (loss, "0" + format(gray, "08b"))}
    if side == 1 or max_splits == 0:
        return options

    # The split marker costs one bit. Combining child tables allocates the remaining splits.
    combined = {1: (0, "1")}
    half = side // 2
    for child_row, child_column in quadrants(row, column, half):
        child = tree_options(pixels, stride, child_row, child_column, half, max_splits - 1)
        following = {}
        for used, (prefix_loss, prefix) in combined.items():
            for child_used, (child_loss, suffix) in child.items():
                total = used + child_used
                candidate = (prefix_loss + child_loss, prefix + suffix)
                if total <= max_splits and (total not in following or candidate < following[total]):
                    following[total] = candidate
        combined = following
    options.update(combined)
    return options


def decode_tree(bits, offset, pixels, stride, row, column, side):
    if offset >= len(bits):
        raise gl.vm.UserError("Truncated tree")
    if bits[offset] == "0":
        end = offset + 9
        if end > len(bits):
            raise gl.vm.UserError("Truncated grayscale leaf")
        gray = int(bits[offset + 1:end], 2)
        for y in range(row, row + side):
            first = y * stride + column
            pixels[first:first + side] = [gray] * side
        return end
    if side == 1:
        raise gl.vm.UserError("Pixel cannot be split")
    half = side // 2
    offset += 1
    for child_row, child_column in quadrants(row, column, half):
        offset = decode_tree(bits, offset, pixels, stride, child_row, child_column, half)
    return offset


class QuadtreePaletteCodec(gl.Contract):
    def __init__(self):
        pass

    @gl.public.write
    def encode(self, coordinate: str, digest: str, budget: u16) -> dict:
        if (len(coordinate) > 240 or not PATH.fullmatch(coordinate)
                or coordinate.split("/")[1] in (".", "..") or not DIGEST.fullmatch(digest)):
            raise gl.vm.UserError("Expected a commit-pinned PGM path and lowercase SHA-256")
        if not 9 <= budget <= MAX_BITS:
            raise gl.vm.UserError("Expected a bit budget from 9 to 597")
        url = "https://raw.githubusercontent.com/" + coordinate

        def acquire():
            return read_raster(url, digest)

        side, pixels = gl.eq_principle.strict_eq(acquire)
        max_splits = min((budget - 9) // 28, (side * side - 1) // 3)
        options = tree_options(pixels, side, 0, 0, side, max_splits)
        error, bit_count, bits = min((loss, len(body), body) for loss, body in options.values())
        return {"url": url, "sha256": digest, "side": side, "budget": budget,
                "squared_error": error, "bit_count": bit_count, "bits": bits}

    @gl.public.view
    def decode(self, side: u8, bits: str) -> list[int]:
        if side not in SIDES or not 9 <= len(bits) <= 9 + 28 * ((side * side - 1) // 3):
            raise gl.vm.UserError("Invalid side or bit count")
        if not re.fullmatch(r"[01]+", bits):
            raise gl.vm.UserError("Expected binary payload")
        pixels = [0] * (side * side)
        if decode_tree(bits, 0, pixels, side, 0, 0, side) != len(bits):
            raise gl.vm.UserError("Trailing bits")
        return pixels
