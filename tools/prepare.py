"""Fetch only pinned public files, then verify each SHA-256 before use."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--offline', action='store_true', help='verify pre-staged files without a network connection')
    p.add_argument('--skip-minilm', action='store_true', help='stage the dataset and BGE only')
    args = p.parse_args()
    sources = json.loads((ROOT/'docs/inputs.json').read_text(encoding='utf-8'))
    for key, spec in sources.items():
        if key == "all-MiniLM-L6-v2" and args.skip_minilm:
            continue
        folder = ROOT/spec["target"]
        folder.mkdir(parents=True,exist_ok=True)
        for name, digest in spec['files'].items():
            file = folder/name
            if not file.exists() and not args.offline:
                from huggingface_hub import hf_hub_download
                hf_hub_download(repo_id=spec['repo_id'],repo_type=spec['repo_type'],
                                filename=name,revision=spec['revision'],local_dir=str(folder))
            if not file.is_file():
                raise FileNotFoundError(file)
            with file.open('rb') as f:
                actual = hashlib.file_digest(f,"sha256").hexdigest()
            if actual != digest:
                raise ValueError(f"SHA-256 mismatch for {file}. No data loaded.")
            print("OK",file.relative_to(ROOT))


if __name__ == '__main__':
    main()
