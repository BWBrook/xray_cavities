import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import check_tracer_sweep_rerun as repeat


@pytest.mark.parametrize("mode,passed,arrays_same,provenance_same", [
    ("same", True, True, True), ("repack", False, True, True),
    ("changed_value", False, False, True), ("changed_binding", False, True, False),
    ("bad_archive", False, None, None),
])
def test_two_fresh_processes_and_packaging_verdict(tmp_path, monkeypatch, mode, passed, arrays_same, provenance_same):
    reader = tmp_path / "fixture_reader.py"
    reader.write_text("""
import hashlib, json, os, sys
from pathlib import Path
import numpy as np
args = dict(zip(sys.argv[1::2], sys.argv[2::2]))
output = Path(args['--output'])
assert not output.exists()
root = Path(args['--support-root'])
with (root / 'processes').open('a') as f:
    f.write(str(os.getpid()) + '\\n')
mode = (root / 'mode').read_text() if output.name == 'second.npz' else 'same'
if mode == 'bad_archive':
    output.write_bytes(b'incomplete archive')
    sys.exit(0)
source = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
binding = dict(case=args['--case'], snapshot_index=int(args['--index']), reader_sha256=source,
               native_sha256='b' * 64 if mode == 'changed_binding' else 'a' * 64)
write = np.savez if mode == 'repack' else np.savez_compressed
write(output, cells=np.array([1, 3 if mode == 'changed_value' else 2]), receipt=json.dumps(binding))
""")
    (tmp_path / "mode").write_text(mode)
    monkeypatch.setattr(repeat, "READER", reader)
    work, receipt = repeat.check(tmp_path, tmp_path / "out")
    assert len(set((tmp_path / "processes").read_text().splitlines())) == 2
    assert json.loads((work / "repeatability.json").read_text()) == receipt
    if mode == "bad_archive":
        assert receipt["status"] == "invalid_archive" and receipt["error"]
        return
    assert (receipt["status"] == "passed") == passed == receipt["byte_identical"]
    assert receipt["arrays_identical"] == arrays_same
    assert receipt["differing_arrays"] == ([] if arrays_same else ["cells"])
    assert receipt["provenance_identical"] == provenance_same
    assert [r["sha256"] for r in receipt["runs"]] == [
        repeat.sha256_file(work / f) for f in ("first.npz", "second.npz")]
