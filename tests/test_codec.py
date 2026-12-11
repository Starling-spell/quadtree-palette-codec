import hashlib
import random
import re
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
BODY = (ROOT / "fixtures/four-blocks.pgm").read_bytes()
COORDINATE = "Starling-spell/quadtree-palette-codec/" + "a" * 40 + "/fixtures/four-blocks.pgm"
URL = "https://raw.githubusercontent.com/" + COORDINATE
DIGEST = hashlib.sha256(BODY).hexdigest()
PIXELS = [0, 0, 100, 100, 0, 100, 100, 100, 200, 200, 255, 255, 200, 200, 255, 255]


@pytest.fixture
def codec(direct_deploy, monkeypatch):
    contract = direct_deploy(str(ROOT / "contracts/QuadtreePaletteCodec.py"))
    module = sys.modules[type(contract._instance).__module__]
    vm = module.gl.vm

    def direct_sandbox(callback):
        # The direct test harness needs the SDK result envelope for strict_eq.
        try:
            return vm.Return(callback())
        except vm.UserError as error:
            return error

    monkeypatch.setattr(vm, "spawn_sandbox", direct_sandbox)
    return contract, module


def mock_raster(vm, body):
    vm.clear_mocks()
    vm.mock_web(re.escape(URL) + "$", {
        "method": "GET", "response": {"status": 200, "headers": {}, "body": body},
    })


def test_live_fixture_and_bit_budgets(codec, direct_vm):
    contract, _ = codec
    mock_raster(direct_vm, BODY)
    for budget, expected_bits, expected_loss in ((9, 9, 133700), (37, 37, 7500), (64, 37, 7500), (65, 65, 0)):
        result = contract.encode(COORDINATE, DIGEST, budget)
        assert direct_vm.run_validator()
        decoded = contract.decode(4, result["bits"])
        loss = sum((pixel - actual) ** 2 for pixel, actual in zip(PIXELS, decoded))
        assert result["squared_error"] == loss == expected_loss
        assert result["bit_count"] == len(result["bits"]) == expected_bits


def test_validator_rejects_changed_pixels(codec, direct_vm):
    contract, _ = codec
    mock_raster(direct_vm, BODY)
    contract.encode(COORDINATE, DIGEST, 37)
    mock_raster(direct_vm, BODY.replace(b"0 0 100", b"1 0 100", 1))
    assert not direct_vm.run_validator()


def test_all_small_tree_topologies(codec):
    _, module = codec
    rng = random.Random(164)
    for _ in range(24):
        pixels = [rng.randrange(256) for _ in range(16)]
        global_loss = min(sum((gray - pixel) ** 2 for pixel in pixels) for gray in range(256))
        blocks = [[pixels[start + offset] for offset in (0, 1, 4, 5)] for start in (0, 2, 8, 10)]
        block_losses = [min(sum((gray - pixel) ** 2 for pixel in block) for gray in range(256)) for block in blocks]
        exhaustive = [(0, global_loss)]
        for mask in range(16):
            exhaustive.append((1 + mask.bit_count(), sum(
                loss for index, loss in enumerate(block_losses) if not mask & (1 << index)
            )))
        for capacity in range(6):
            options = module.tree_options(pixels, 4, 0, 0, 4, capacity)
            result = min((loss, splits) for splits, (loss, _) in options.items())
            assert result == min((loss, splits) for splits, loss in exhaustive if splits <= capacity)


def test_decoder_rejects_invalid_payload(codec):
    contract, module = codec
    for bits in ("00000000", "0000000000", "1" * 37, "000000002"):
        with pytest.raises(module.gl.vm.UserError):
            contract.decode(2, bits)
