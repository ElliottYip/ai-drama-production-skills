#!/usr/bin/env python3
import argparse
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path


EXPANSIONS = {
    "桥接": "scene bridge transition arrival departure threshold crossing journey entrance",
    "转场": "scene bridge transition arrival departure threshold crossing",
    "进入": "arrival entrance threshold crossing door spatial entry",
    "背景": "episode setup identity situation context visual exposition",
    "交代": "episode setup information reveal context exposition",
    "对白": "dialogue colloquial banter interruption subtext action reaction",
    "生活化": "colloquial dialogue banter interruption reaction",
    "潜台词": "subtext status conflict evasion implication",
    "反转": "reversal reveal double cross turning point",
    "悬念": "suspense jeopardy cliffhanger hook withheld information",
    "动机": "motivation goal decision consequence",
    "节奏": "pacing escalation compression beat action reaction",
    "第一集": "pilot episode setup identity situation motivation hook",
    "短剧": "compression beat hook visual exposition transition",
}

LAYERS = {
    "scene": {"scene_mechanism", "scene_bridge", "threshold_crossing", "spatial_entry", "attention_shift", "prop_business", "action_reaction", "conflict_entry", "bargaining", "pressure", "reveal", "reversal", "visual_reveal", "escalation"},
    "dialogue_zh": {"colloquial_dialogue", "functional_dialogue", "request", "refusal", "correction", "confirmation", "information_handoff", "subtext", "interruption", "banter", "character_voice", "action_reaction"},
    "shortform_beat": {"shortform_beat", "ten_second_information_gain", "compression", "pacing", "turning_point", "hook", "episode_hook", "payoff", "cliffhanger", "cause_effect", "repetition_with_change", "consequence"},
}


def tokens(text):
    return re.findall(r"[a-z0-9']+|[\u4e00-\u9fff]", text.lower())


def expand(query):
    extra = [value for key, value in EXPANSIONS.items() if key in query]
    return query + " " + " ".join(extra)


EMBEDDING_BACKEND = "hash-char-ngram-zh-v1"
EMBEDDING_DIM = 4096


def embed(text):
    """Deterministic dense char/token embedding for local, auditable ranking."""
    normalized = re.sub(r"\s+", " ", text.lower()).strip()
    features = []
    compact = re.sub(r"\s+", "", normalized)
    for n, weight in ((1, 0.35), (2, 1.0), (3, 0.7)):
        features.extend((compact[i:i+n], weight) for i in range(max(0, len(compact)-n+1)))
    features.extend((token, 1.4) for token in re.findall(r"[a-z0-9']+", normalized))
    vector = [0.0] * EMBEDDING_DIM
    for feature, weight in features:
        raw = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
        bucket = int.from_bytes(raw[:4], "big") % EMBEDDING_DIM
        sign = 1.0 if raw[4] & 1 else -1.0
        vector[bucket] += sign * weight
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


def cosine(left, right):
    return sum(a*b for a, b in zip(left, right))


def retrieval_terms(text):
    compact = re.sub(r"\s+", "", text.lower())
    chinese = "".join(re.findall(r"[\u4e00-\u9fff]", compact))
    return {chinese[i:i+2] for i in range(max(0, len(chinese)-1))} | set(re.findall(r"[a-z0-9']{3,}", text.lower()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--query", default="")
    p.add_argument("--layer", choices=sorted(LAYERS), required=False)
    p.add_argument("--document-id")
    p.add_argument("--chunk-id")
    p.add_argument("--context", type=int, default=2)
    p.add_argument("--top-k", type=int, default=5)
    p.add_argument("--format", choices=["json", "markdown"], default="json")
    p.add_argument("--index", type=Path, default=Path(__file__).resolve().parents[1] / "assets" / "corpus" / "index.jsonl")
    args = p.parse_args()
    rows = [json.loads(x) for x in args.index.read_text().splitlines() if x.strip()]
    rows = [row for row in rows if row.get("auto_retrieval") is True and row.get("production_scope") == "zh_vertical_short_drama"]
    if args.layer:
        allowed = LAYERS[args.layer]
        rows = [row for row in rows if args.layer in row.get("rag_layers", []) and allowed.intersection(row.get("techniques", []))]
        if args.layer == "dialogue_zh":
            rows = [row for row in rows if row.get("language") == "zh" or row.get("cross_language_mechanism") is True]
    if args.chunk_id:
        positions = {row["chunk_id"]: n for n, row in enumerate(rows)}
        if args.chunk_id not in positions:
            raise SystemExit(f"unknown chunk_id: {args.chunk_id}")
        center = positions[args.chunk_id]
        document_id = rows[center]["document_id"]
        same_doc = [row for row in rows if row["document_id"] == document_id]
        local = next(n for n, row in enumerate(same_doc) if row["chunk_id"] == args.chunk_id)
        start, end = max(0, local - args.context), min(len(same_doc), local + args.context + 1)
        hits = [x | {"score": 1.0} for x in same_doc[start:end]]
    elif args.document_id:
        hits = [x | {"score": 1.0} for x in rows if x["document_id"] == args.document_id][:args.top_k]
    else:
        if args.layer:
            args.top_k = 3
        q_vector = embed(expand(args.query))
        docs = []
        for row in rows:
            searchable = (" ".join(row["techniques"]) + " ") * 3 + (row["summary"] + " ") * 2 + row["text"]
            score = cosine(q_vector, embed(searchable))
            if retrieval_terms(expand(args.query)) & retrieval_terms(searchable):
                docs.append(row | {"score": round(score, 6), "embedding_score": round(score, 6), "embedding_backend": EMBEDDING_BACKEND})
        docs.sort(key=lambda x: (-x["score"], x["chunk_id"]))
        hits = [row | {"embedding_rank": rank} for rank, row in enumerate(docs[:args.top_k], 1)]
    if not hits and args.layer:
        payload = {"status": "NO_EVIDENCE", "layer": args.layer, "query": args.query, "hits": []}
        if args.format == "json":
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(f"NO_EVIDENCE layer={args.layer} query={args.query}")
        return
    if args.format == "json":
        print(json.dumps(hits, ensure_ascii=False, indent=2))
    else:
        for row in hits:
            excerpt = re.sub(r"\s+", " ", row["text"]).strip()[:700]
            print(f"## {row['title']} — {row['chunk_id']} — score {row['score']}")
            if row.get("embedding_rank"):
                print(f"Embedding: {row['embedding_backend']} | rank {row['embedding_rank']} | cosine {row['embedding_score']}")
            print(f"Techniques: {', '.join(row['techniques'])}")
            print(f"Rights: {row['rights_class']} | Source: {row['source_url']}")
            print(f"Mechanism note: {row['summary']}")
            if row.get("forbidden_transfers"):
                print(f"Do not transfer: {', '.join(row['forbidden_transfers'])}")
            print(f"Evidence excerpt: {excerpt}\n")


if __name__ == "__main__":
    main()
