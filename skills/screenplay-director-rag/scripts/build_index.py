#!/usr/bin/env python3
import argparse
import hashlib
import json
import re
from pathlib import Path

SCENE = {"scene_mechanism", "scene_bridge", "threshold_crossing", "spatial_entry", "attention_shift", "prop_business", "action_reaction", "conflict_entry", "bargaining", "pressure", "reveal", "reversal", "visual_reveal", "escalation"}
BEAT = {"shortform_beat", "ten_second_information_gain", "compression", "pacing", "turning_point", "hook", "episode_hook", "payoff", "cliffhanger", "cause_effect", "repetition_with_change", "consequence"}
DIALOGUE = {"colloquial_dialogue", "functional_dialogue", "request", "refusal", "correction", "confirmation", "information_handoff", "subtext", "interruption", "banter", "character_voice"}

def classify_layers(source):
    if source.get("rag_layers"):
        return source["rag_layers"]
    techniques = set(source.get("techniques", []))
    layers = []
    if techniques & SCENE: layers.append("scene")
    if techniques & BEAT: layers.append("shortform_beat")
    if techniques & DIALOGUE and (source.get("language") == "zh" or source.get("cross_language_mechanism") is True):
        layers.append("dialogue_zh")
    return layers


def chunks(text: str, target: int = 1200, overlap: int = 180):
    text = re.sub(r"\r\n?", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    blocks = [x.strip() for x in re.split(r"\n{2,}", text) if x.strip()]
    out, current = [], ""
    for block in blocks:
        if current and len(current) + len(block) + 2 > target:
            out.append(current)
            current = current[-overlap:] + "\n\n" + block
        else:
            current = block if not current else current + "\n\n" + block
    if current:
        out.append(current)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus-dir", type=Path, default=Path(__file__).resolve().parents[1] / "assets" / "corpus")
    args = parser.parse_args()
    root = args.corpus_dir
    sources = [json.loads(line) for line in (root / "sources.jsonl").read_text().splitlines() if line.strip()]
    rows = []
    for source in sources:
        if source["admission"] != "full_text" or source.get("auto_retrieval") is not True:
            continue
        path = root / source["text_path"]
        text = path.read_text(errors="replace")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if source.get("sha256") and source["sha256"] != digest:
            raise SystemExit(f"hash mismatch: {source['id']}")
        for n, chunk in enumerate(chunks(text), 1):
            rows.append({
                "chunk_id": f"{source['id']}:{n:04d}",
                "document_id": source["id"],
                "title": source["title"],
                "year": source.get("year"),
                "rights_class": source["rights_class"],
                "source_url": source["source_url"],
                "language": source.get("language"),
                "cross_language_mechanism": source.get("cross_language_mechanism", False),
                "production_scope": source.get("production_scope"),
                "auto_retrieval": True,
                "rag_layers": classify_layers(source),
                "techniques": source.get("techniques", []),
                "summary": source.get("summary", ""),
                "forbidden_transfers": source.get("forbidden_transfers", []),
                "text": chunk,
            })
    with (root / "index.jsonl").open("w") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({"documents": len([s for s in sources if s['admission']=='full_text']), "chunks": len(rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
