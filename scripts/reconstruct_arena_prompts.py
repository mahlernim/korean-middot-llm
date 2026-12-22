"""Reconstruct the 200 benchmark and 150 replication Chatbot Arena prompts locally by ID and SHA-256.

Raw human user prompts from lmarena-ai/arena-human-preference-140k are not redistributed in this repository.
This helper recovers the exact Korean prompt texts from the public Hugging Face dataset (or a local JSON export)
and verifies every prompt against its recorded SHA-256 hash.

Usage:
  python scripts/reconstruct_arena_prompts.py --out-dir reconstructed_prompts
  python scripts/reconstruct_arena_prompts.py --local-arena-json /path/to/arena_rows.json --verify-only
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from metrics import message_text

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "data" / "prompts_and_identifiers.json"


def load_arena_lookup(local_json: str | None) -> dict[str, str]:
    if local_json:
        rows = json.loads(Path(local_json).read_text(encoding="utf-8"))
    else:
        try:
            from datasets import load_dataset
        except ImportError as exc:
            raise SystemExit("Install the optional Hugging Face datasets package (pip install datasets) or pass --local-arena-json.") from exc
        rows = load_dataset("lmarena-ai/arena-human-preference-140k", split="train")

    id_to_prompt: dict[str, str] = {}
    for r in rows:
        if r.get("language") not in (None, "ko"):
            continue
        aa = r.get("conversation_a") or []
        if aa and aa[0].get("role") == "user":
            id_to_prompt[str(r["id"])] = message_text(aa[0])
    return id_to_prompt


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--local-arena-json", default=None, help="Optional local JSON dump of Korean Arena rows")
    ap.add_argument("--out-dir", default=str(ROOT / "reconstructed_prompts"))
    ap.add_argument("--verify-only", action="store_true", help="Verify all 350 hashes without writing prompt files")
    args = ap.parse_args()

    bundle = json.loads(BUNDLE.read_text(encoding="utf-8"))
    id_to_prompt = load_arena_lookup(args.local_arena_json)

    aux_path = ROOT / "data" / "auxiliary_prompt_identifiers.json"
    pairs = [
        (bundle, "benchmark_prompts_200", "benchmark_prompts_200.jsonl"),
        (bundle, "replication_prompts_150", "replication_prompts_150.jsonl"),
    ]
    if aux_path.is_file():
        pairs.append((json.loads(aux_path.read_text(encoding="utf-8")), "symbol_exposure_prompts_40", "symbol_exposure_prompts_40.jsonl"))
    for src_obj, key, out_name in pairs:
        entries = src_obj[key]
        recovered = []
        for item in entries:
            rid = item["arena_row_id"]
            if rid not in id_to_prompt:
                raise RuntimeError(f"Missing arena_row_id {rid} for {item['prompt_id']}")
            text = id_to_prompt[rid]
            sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
            if sha != item["prompt_sha256"]:
                raise RuntimeError(f"SHA-256 mismatch for {item['prompt_id']}")
            recovered.append({**item, "prompt": text})
        print(f"Verified {len(recovered)}/{len(entries)} prompts for {key} (100% SHA-256 match)")
        if not args.verify_only:
            out_dir = Path(args.out_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            with (out_dir / out_name).open("w", encoding="utf-8") as fh:
                for row in recovered:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
