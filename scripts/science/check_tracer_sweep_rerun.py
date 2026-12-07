"""Run the registered G-HI/20 tracer reader twice with the current Python and NumPy."""
import argparse
import filecmp
import json
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import mkdtemp
from time import monotonic
from zipfile import BadZipFile
import zlib

import numpy as np

from snapshot_energy import sha256_file


READER = Path(__file__).with_name("measure_lobe_tracer_sweep.py")


def changed_arrays(first, second):
    with np.load(first, allow_pickle=False) as a, np.load(second, allow_pickle=False) as b:
        left = set(a.files) - {"receipt"}
        right = set(b.files) - {"receipt"}
        changed = left ^ right
        for key in left & right:
            x, y = a[key], b[key]
            if x.dtype != y.dtype or not np.array_equal(x, y):
                changed.add(key)
    return sorted(changed)


def check(support_root, output_dir, assets=None, native=None):
    output_dir.mkdir(parents=True, exist_ok=True)
    work = Path(mkdtemp(dir=output_dir, prefix="G-HI_0020_repeat_"))
    command = [sys.executable, str(READER), "--case", "G-HI", "--index", "20",
               "--support-root", str(support_root)]
    if assets is not None:
        command.extend(["--assets", str(assets)])
    if native is not None:
        command.extend(["--native", str(native)])

    reader_hash = sha256_file(READER)
    receipt = {"case": "G-HI", "snapshot_index": 20, "reader_sha256": reader_hash,
               "python_version": platform.python_version(), "numpy_version": np.__version__,
               "zlib_version": zlib.ZLIB_RUNTIME_VERSION, "runs": [], "status": "reader_failed"}
    paths = [work / "first.npz", work / "second.npz"]
    bindings = []
    for path in paths:
        start = monotonic()
        process = subprocess.run([*command, "--output", str(path)])
        run = {"archive": path.name, "returncode": process.returncode, "seconds": round(monotonic() - start, 3)}
        receipt["runs"].append(run)
        if process.returncode != 0:
            break
        try:
            run["sha256"] = sha256_file(path)
            with np.load(path, allow_pickle=False) as data:
                bound = json.loads(data["receipt"].item())
            if ((bound["case"], bound["snapshot_index"]) != ("G-HI", 20)
                    or bound["reader_sha256"] != reader_hash):
                raise ValueError("Unexpected reader or snapshot in embedded receipt")
            run["native_sha256"] = bound["native_sha256"]
        except (OSError, ValueError, KeyError, BadZipFile) as error:
            receipt.update(status="invalid_archive", error=str(error))
            break
        bindings.append(bound)
    else:
        a, b = receipt["runs"]
        identical = a["sha256"] == b["sha256"] and filecmp.cmp(*paths, shallow=False)
        receipt.update(byte_identical=identical, provenance_identical=bindings[0] == bindings[1])
        try:
            differences = [] if identical else changed_arrays(*paths)
            receipt.update(differing_arrays=differences, arrays_identical=not differences,
                           status="passed" if identical else "archive_mismatch")
        except (OSError, ValueError, BadZipFile) as error:
            receipt.update(status="invalid_archive", error=str(error))
    (work / "repeatability.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return work, receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--support-root", type=Path, required=True, help="November per-output support projections")
    parser.add_argument("--output-dir", type=Path, required=True, help="Private parent for two fresh NPZs and a receipt")
    parser.add_argument("--assets", type=Path, help="Science assets to pass to the registered reader")
    parser.add_argument("--native", type=Path, help="Relocated native snapshot to pass to the registered reader")
    args = parser.parse_args()
    directory, result = check(args.support_root, args.output_dir, args.assets, args.native)
    print(result["status"], directory / "repeatability.json")
    sys.exit(0 if result["status"] == "passed" else 1)
