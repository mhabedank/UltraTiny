"""specs/011 contracts/lab-image.md: UTLB layout, tensor order, golden file, kernel checksums."""

import struct
import zlib
from pathlib import Path

import numpy as np

from ultratiny.lab.costs import lab_arena
from ultratiny.lab.export import (
    expected_checksums,
    pack_bit2,
    pack_ternary,
    random_state,
    tensor_order,
    write_golden,
    write_image,
)
from ultratiny.lab.shapes import find_shape

FIX = Path(__file__).parents[2] / "runtime" / "lab" / "tests" / "fixtures"


def test_header_and_crc(tmp_path):
    s = find_shape("S", "tiny", 98)
    data = write_image(s, random_state(s, 3), tmp_path / "s.utlb", random=True, kernels=False)
    assert data[:4] == b"UTLB" and len(data) % 4 == 0
    ver, core, flags = struct.unpack_from("<HBB", data, 4)
    assert (ver, core, flags) == (1, 2, 1)
    params, arena, t_off, n_t, test_off, total, crc = struct.unpack_from("<7I", data, 20)
    assert params == s.params and arena == lab_arena(s) and total == len(data)
    assert n_t == len(tensor_order(s)) and test_off == 0 and t_off == 64
    assert crc == zlib.crc32(data[64:]) & 0xFFFFFFFF


def test_tensor_order_matches_c_counts():
    per = {"G": 7, "S": 7, "R": 16}  # utlab_layer_tensors in runtime/lab/utlab_cores.c
    for core, n in per.items():
        s = find_shape(core, "60k", 98)
        assert len(tensor_order(s)) == 3 + s.n_layers * n + 1


def test_committed_fixtures_are_reproducible(tmp_path):
    for core in "GSR":
        s = find_shape(core, "tiny", 98)
        st = random_state(s, 3)
        data = write_image(s, st, tmp_path / "x.utlb", random=True, kernels=core == "G")
        assert data == (FIX / f"lab_{core}.utlb").read_bytes()
        write_golden(s, st, tmp_path / "g.txt")
        assert (tmp_path / "g.txt").read_text() == (FIX / f"lab_{core}_golden.txt").read_text()
    s = find_shape("G", "tiny", 98)
    rows = expected_checksums(s, random_state(s, 3))
    want = (FIX / "lab_kernels_expected.txt").read_text().split()
    assert [x for r in rows for x in r] == want


def test_bit_packing():
    codes = np.arange(32, dtype=np.uint32).reshape(2, 16) % 4
    w = pack_bit2(codes)
    assert [(int(w[0, 0]) >> (2 * k)) & 3 for k in range(16)] == codes[0].tolist()
    t = np.zeros((1, 32), dtype=np.int32)
    t[0, 3], t[0, 31] = 1, -1
    p = pack_ternary(t)
    assert int(p[0, 0]) == 1 << 3 and int(p[0, 1]) == 1 << 31
