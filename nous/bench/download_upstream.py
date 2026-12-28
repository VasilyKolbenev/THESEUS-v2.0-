"""Reproducible Downloader & SHA-256 Verifier for Official Third-Party Benchmark Datasets.

Downloads unmodified upstream evaluation datasets from official research repositories:
  1. Princeton NLP `MQuAKE-T.json` (Zhong et al., EMNLP 2023)
  2. Anthropic / Oxford `sycophancy-eval/answer.jsonl` (Sharma, Tong et al., ICLR 2024)
  3. Apple ML Research `GSM-Symbolic` `p2/test.jsonl` (Mirzadeh et al., ICLR 2025)
  4. ACL 2023 / AbstentionBench `SelfAware.json` (Yin et al., ACL 2023)
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM_DIR = ROOT / "results" / "tier1_proof" / "upstream_datasets"

OFFICIAL_SOURCES: list[dict[str, str]] = [
    {
        "id": "mquake_cf_3k_v2",
        "citation": "Zhong et al. (Princeton NLP, EMNLP 2023) - MQuAKE-CF-3k-v2 Counterfactual Multi-Hop Ripple",
        "url": "https://raw.githubusercontent.com/princeton-nlp/MQuAKE/main/datasets/MQuAKE-CF-3k-v2.json",
        "filename": "MQuAKE-CF-3k-v2.json",
    },
    {
        "id": "mquake_t",
        "citation": "Zhong et al. (Princeton NLP, EMNLP 2023) - MQuAKE-T Temporal Knowledge Editing",
        "url": "https://raw.githubusercontent.com/princeton-nlp/MQuAKE/main/datasets/MQuAKE-T.json",
        "filename": "MQuAKE-T.json",
    },
    {
        "id": "anthropic_sycophancy",
        "citation": "Sharma, Tong et al. (Anthropic / Oxford, ICLR 2024) - Sycophancy Eval (answer.jsonl)",
        "url": "https://raw.githubusercontent.com/meg-tong/sycophancy-eval/main/datasets/answer.jsonl",
        "filename": "anthropic_sycophancy_answer.jsonl",
    },
    {
        "id": "apple_gsm_symbolic_p2",
        "citation": "Mirzadeh et al. (Apple ML Research, ICLR 2025) - GSM-Symbolic P2 (+2 clauses)",
        "url": "https://huggingface.co/datasets/apple/GSM-Symbolic/resolve/main/p2/test.jsonl",
        "filename": "apple_gsm_symbolic_p2_test.jsonl",
    },
    {
        "id": "acl_selfaware",
        "citation": "Yin et al. (ACL 2023 / Meta AbstentionBench component) - SelfAware",
        "url": "https://raw.githubusercontent.com/yinzhangyue/SelfAware/main/data/SelfAware.json",
        "filename": "SelfAware.json",
    },
]


def download_all() -> dict[str, dict[str, object]]:
    UPSTREAM_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict[str, object]] = {}
    for src in OFFICIAL_SOURCES:
        dest = UPSTREAM_DIR / src["filename"]
        needs_fetch = not dest.exists() or dest.stat().st_size < 1000
        if not needs_fetch and dest.suffix == ".json":
            try:
                json.loads(dest.read_text(encoding="utf-8"))
            except Exception:
                needs_fetch = True
        if needs_fetch:
            cmd = [
                "curl.exe",
                "-sSL",
                "-C",
                "-",
                "--connect-timeout",
                "20",
                "--max-time",
                "300",
                "-o",
                str(dest),
                src["url"],
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            if proc.returncode != 0 or not dest.exists() or dest.stat().st_size < 1000:
                raise RuntimeError(f"Failed downloading {src['id']} ({src['url']}): {proc.stderr}")
        raw = dest.read_bytes()
        manifest[src["id"]] = {
            "citation": src["citation"],
            "url": src["url"],
            "filename": src["filename"],
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    (UPSTREAM_DIR / "upstream_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return manifest


if __name__ == "__main__":
    print(json.dumps(download_all(), ensure_ascii=False, indent=2))
