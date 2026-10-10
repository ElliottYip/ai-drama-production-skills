#!/usr/bin/env python3
"""Deterministically import audited Chinese sources into the three-layer corpus."""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_wikitext(text: str) -> str:
    text = re.sub(r"\{\{Header.*?\}\}", "", text, flags=re.S)
    text = re.sub(r"\{\{(?:gap|center)\|([^{}]*)\}\}", r"\1", text)
    text = re.sub(r"\{\{dent\|[^|{}]*\|[^|{}]*\|", "", text)
    text = text.replace("}}", "")
    text = re.sub(r"'''?", "", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def crosswoz_excerpt(zip_path: Path, limit: int = 36) -> str:
    with zipfile.ZipFile(zip_path) as archive:
        data = json.loads(archive.read("train.json"))
    chosen = []
    for did in sorted(data, key=lambda value: int(value)):
        row = data[did]
        messages = row.get("messages", [])
        if row.get("type") != "不独立多领域" or not 10 <= len(messages) <= 24:
            continue
        task = "；".join(row.get("task description", []))
        lines = [f"=== dialogue_id={did} | task={task} ==="]
        for message in messages:
            role = "用户" if message.get("role") == "usr" else "服务方"
            lines.append(f"{role}：{message.get('content','')}")
        chosen.append("\n".join(lines))
        if len(chosen) == limit:
            break
    if len(chosen) < limit:
        raise SystemExit(f"CrossWOZ selection too small: {len(chosen)}")
    return "\n\n".join(chosen) + "\n"


def upsert(rows, source):
    return [row for row in rows if row["id"] != source["id"]] + [source]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--wikisource", type=Path, required=True)
    p.add_argument("--crosswoz", type=Path, required=True)
    p.add_argument("--rhythm", type=Path, required=True)
    p.add_argument("--opening", type=Path, required=True)
    p.add_argument("--hook", type=Path, required=True)
    p.add_argument("--corpus-dir", type=Path, default=Path(__file__).resolve().parents[1] / "assets" / "corpus")
    args = p.parse_args()
    text_dir = args.corpus_dir / "text"
    text_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "ZH-PD-1919-LIFELONG-EVENT": (text_dir / "zh-pd-1919-lifelong-event.txt", clean_wikitext(args.wikisource.read_text(encoding="utf-8"))),
        "ZH-APACHE-CROSSWOZ-CURATED": (text_dir / "zh-apache-crosswoz-curated.txt", crosswoz_excerpt(args.crosswoz)),
        "ZH-MIT-SHORT-DRAMA-BEATS": (text_dir / "zh-mit-short-drama-beats.txt", "\n\n".join([args.rhythm.read_text(), args.opening.read_text(), args.hook.read_text()])),
    }
    for path, content in outputs.values():
        path.write_text(content, encoding="utf-8")
    source_path = args.corpus_dir / "sources.jsonl"
    rows = [json.loads(line) for line in source_path.read_text().splitlines() if line.strip()]
    additions = [
        {"id":"ZH-PD-1919-LIFELONG-EVENT","title":"终身大事（游戏的喜剧）","year":1919,"admission":"full_text","rights_class":"public_domain","rights_basis_url":"https://zh.wikisource.org/wiki/終身大事（遊戲的喜劇）","source_url":"https://zh.wikisource.org/wiki/終身大事（遊戲的喜劇）","text_path":"text/zh-pd-1919-lifelong-event.txt","language":"zh","cross_language_mechanism":False,"rag_layers":["scene"],"techniques":["scene_mechanism","spatial_entry","conflict_entry","bargaining","pressure","reversal","prop_business","action_reaction"],"summary":"公版中文独幕剧。只抽取人物如何进入、物件如何触发行动、家庭权力如何形成阻拦与反转；旧式措辞不作为现代口语范本。"},
        {"id":"ZH-APACHE-CROSSWOZ-CURATED","title":"CrossWOZ curated Chinese task dialogues","year":2020,"admission":"full_text","rights_class":"apache_2_0","rights_basis_url":"https://github.com/thu-coai/CrossWOZ/blob/master/LICENSE","source_url":"https://github.com/thu-coai/CrossWOZ","text_path":"text/zh-apache-crosswoz-curated.txt","language":"zh","cross_language_mechanism":False,"rag_layers":["dialogue_zh"],"techniques":["functional_dialogue","colloquial_dialogue","request","refusal","correction","confirmation","information_handoff"],"summary":"从 Apache-2.0 CrossWOZ 按固定条件抽取的 36 段人工中文任务对话，用于请求、确认、否定、改口和信息交接；不承担戏剧冲突或人物塑造。"},
        {"id":"ZH-MIT-SHORT-DRAMA-BEATS","title":"开源微短剧开场、节奏与钩子方法","year":2025,"admission":"full_text","rights_class":"mit","rights_basis_url":"https://github.com/0xsline/short-drama/blob/main/LICENSE","source_url":"https://github.com/0xsline/short-drama","text_path":"text/zh-mit-short-drama-beats.txt","language":"zh","cross_language_mechanism":False,"rag_layers":["shortform_beat"],"techniques":["shortform_beat","ten_second_information_gain","compression","pacing","turning_point","hook","episode_hook","payoff","cliffhanger","cause_effect"],"summary":"MIT 开源中文微短剧方法文档，提供开场、单集微结构、节奏波形和钩子案例；只用于节拍设计，不提供角色或项目剧情事实。"},
    ]
    for source in additions:
        source["sha256"] = digest(outputs[source["id"]][0])
        rows = upsert(rows, source)
    source_path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")
    print(json.dumps({"imported": [s["id"] for s in additions], "hashes": {sid:digest(path) for sid,(path,_) in outputs.items()}}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
