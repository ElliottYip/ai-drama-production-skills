#!/usr/bin/env python3
"""Import audited MIT short-drama craft sources and narrow the production pool."""
import argparse
import hashlib
import json
from pathlib import Path


ACTIVE_IDS = {
    "ZH-MIT-DRAMA-SCENE-COVERAGE",
    "ZH-MIT-DRAMA-DIALOGUE",
    "ZH-MIT-SHORT-DRAMA-BEATS",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def upsert(rows, source):
    return [row for row in rows if row["id"] != source["id"]] + [source]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--scene-coverage", type=Path, required=True)
    p.add_argument("--dialogue-craft", type=Path, required=True)
    p.add_argument("--corpus-dir", type=Path, default=Path(__file__).resolve().parents[1] / "assets" / "corpus")
    args = p.parse_args()
    text_dir = args.corpus_dir / "text"
    text_dir.mkdir(parents=True, exist_ok=True)

    scene_path = text_dir / "zh-mit-drama-scene-coverage.txt"
    dialogue_path = text_dir / "zh-mit-drama-dialogue.txt"
    scene_path.write_text(args.scene_coverage.read_text(encoding="utf-8"), encoding="utf-8")
    dialogue_path.write_text(args.dialogue_craft.read_text(encoding="utf-8"), encoding="utf-8")

    source_path = args.corpus_dir / "sources.jsonl"
    rows = [json.loads(line) for line in source_path.read_text().splitlines() if line.strip()]
    for row in rows:
        row["auto_retrieval"] = row["id"] in ACTIVE_IDS
        row["production_scope"] = "zh_vertical_short_drama" if row["id"] in ACTIVE_IDS else "catalog_only"

    additions = [
        {
            "id": "ZH-MIT-DRAMA-SCENE-COVERAGE",
            "title": "中文短剧连续场景覆盖与镜头叙事方法",
            "year": 2026,
            "admission": "full_text",
            "rights_class": "mit",
            "rights_basis_url": "https://github.com/worldwonderer/drama-skills/blob/main/LICENSE",
            "source_url": "https://github.com/worldwonderer/drama-skills/blob/main/skills/short-drama-storyboard/references/production-shot-grammar.md",
            "text_path": "text/zh-mit-drama-scene-coverage.txt",
            "language": "zh",
            "cross_language_mechanism": False,
            "rag_layers": ["scene"],
            "techniques": ["scene_mechanism", "continuous_scene_coverage", "master_shot", "insert_closeup", "reaction_closeup", "action_reaction", "prop_business", "cut_motivation", "scene_bridge", "tail_frame_continuation"],
            "summary": "MIT 中文短剧分镜工艺。按场景议程、动作转向、听者后果和信息位置决定是否切镜；允许同一机位持续表演，关键物证或反应才切特写，不按台词、标点或景别配额拆镜。",
            "forbidden_transfers": ["one_dialogue_line_per_shot", "shot_size_quota", "camera_move_quota", "emotion_to_closeup_template"],
            "auto_retrieval": True,
            "production_scope": "zh_vertical_short_drama",
            "sha256": digest(scene_path),
        },
        {
            "id": "ZH-MIT-DRAMA-DIALOGUE",
            "title": "中文短剧对白：议程、策略、潜台词与权力变化",
            "year": 2026,
            "admission": "full_text",
            "rights_class": "mit",
            "rights_basis_url": "https://github.com/worldwonderer/drama-skills/blob/main/LICENSE",
            "source_url": "https://github.com/worldwonderer/drama-skills/blob/main/skills/short-drama-write/references/dialogue-craft.md",
            "text_path": "text/zh-mit-drama-dialogue.txt",
            "language": "zh",
            "cross_language_mechanism": False,
            "rag_layers": ["dialogue_zh"],
            "techniques": ["colloquial_dialogue", "functional_dialogue", "subtext", "interruption", "character_voice", "bargaining", "refusal", "correction", "information_handoff", "action_reaction"],
            "summary": "MIT 中文短剧对白方法。先定义人物议程、筹码、风险和策略变化，再写口语；每轮对白要回应对手并改变权力、关系、知识或选择。",
            "forbidden_transfers": ["copy_example_dialogue", "catchphrase_as_character_voice", "dialogue_to_camera_mapping"],
            "auto_retrieval": True,
            "production_scope": "zh_vertical_short_drama",
            "sha256": digest(dialogue_path),
        },
    ]
    for source in additions:
        rows = upsert(rows, source)

    # The existing MIT beat source remains active, but it may only alter beat
    # timing and hooks; fast-cut suggestions never cross into shot coverage.
    for row in rows:
        if row["id"] == "ZH-MIT-SHORT-DRAMA-BEATS":
            row.update({
                "auto_retrieval": True,
                "production_scope": "zh_vertical_short_drama",
                "forbidden_transfers": ["fast_cut_as_default", "scene_count_quota", "shot_size_quota", "camera_move_instruction"],
            })

    source_path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")
    print(json.dumps({"active_ids": sorted(ACTIVE_IDS), "catalog_only": len(rows) - len(ACTIVE_IDS)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
