"""Regenerate the main analysis in an isolated directory from recorded rows."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parent = ROOT / "reanalysis"
    parent.mkdir(exist_ok=True)
    dest = Path(tempfile.mkdtemp(dir=parent, prefix="run-"))
    print("Writing", dest, flush=True)
    for rel in ["docs/frozen_phase2_config.json", "docs/forgetting_mechanism_unit_proof.json",
                "src/analyze_phase2_results.py", "src/routing_core.py", "src/unit_forgetting_mechanism.py"]:
        (dest / rel).parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / rel, dest / rel)
    (dest / "results").mkdir()
    for suite in ["core", "ablations"]:
        f = f"phase2_{suite}_per_seed.jsonl"
        shutil.copyfile(ROOT / "reference" / f, dest / "results" / f)
    subprocess.run([sys.executable, "-X", "utf8", "-B", "src/unit_forgetting_mechanism.py"],
                   cwd=dest, stdout=subprocess.DEVNULL, check=True)
    subprocess.run([sys.executable, "-X", "utf8", "-B", "src/analyze_phase2_results.py"],
                   cwd=dest, check=True)
    stats = json.loads((dest / "results/phase2_summary_tables.json").read_text("utf-8"))
    for name, expected in stats["input_sha256"].items():
        if expected != hashlib.sha256((dest / name).read_bytes()).hexdigest():
            raise ValueError("Input digest differs for " + name)
    print("PASS. Refreshed analysis digests agree with all four inputs.")


if __name__ == "__main__":
    main()
