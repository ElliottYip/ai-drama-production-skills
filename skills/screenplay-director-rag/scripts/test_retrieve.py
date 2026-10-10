#!/usr/bin/env python3
import json
import subprocess
import sys
from pathlib import Path


script = Path(__file__).with_name("retrieve.py")


def retrieve(query):
    out = subprocess.check_output([sys.executable, str(script), "--query", query, "--top-k", "5", "--format", "json"], text=True)
    return json.loads(out)

def retrieve_layer(layer, query):
    out = subprocess.check_output([sys.executable, str(script), "--layer", layer, "--query", query, "--top-k", "5", "--format", "json"], text=True)
    return json.loads(out)


bridge = retrieve_layer("scene", "同一古董店交易场，连续对白覆盖，关键证据才切特写，避免按台词拆镜")
assert any(x["document_id"] == "ZH-MIT-DRAMA-SCENE-COVERAGE" and "continuous_scene_coverage" in x["techniques"] for x in bridge)

pilot = retrieve_layer("shortform_beat", "第一集交代主角处境，十秒信息增量，结尾行动钩子")
assert any(x["document_id"] == "ZH-MIT-SHORT-DRAMA-BEATS" for x in pilot)

dialogue_general = retrieve_layer("dialogue_zh", "中文短剧交易对白，角色有议程，台词推动权力变化")
assert any(x["document_id"] == "ZH-MIT-DRAMA-DIALOGUE" for x in dialogue_general)

bridge_hit = next(x for x in bridge if x["document_id"] == "ZH-MIT-DRAMA-SCENE-COVERAGE")
context = json.loads(subprocess.check_output([sys.executable, str(script), "--chunk-id", bridge_hit["chunk_id"], "--context", "1", "--format", "json"], text=True))
assert context and all(x["document_id"] == bridge_hit["document_id"] for x in context)
assert bridge_hit["chunk_id"] in {x["chunk_id"] for x in context}

scene = retrieve_layer("scene", "同一交易场连续表演，主机位保持，证据特写切入，尾帧续拍")
assert scene and scene[0]["document_id"] == "ZH-MIT-DRAMA-SCENE-COVERAGE"
assert all("scene" in x["rag_layers"] for x in scene)

dialogue = retrieve_layer("dialogue_zh", "交易双方提出要求、拒绝、换策略，中文口语带关系和潜台词")
assert dialogue and dialogue[0]["document_id"] == "ZH-MIT-DRAMA-DIALOGUE"
assert all(x["language"] == "zh" or x["cross_language_mechanism"] for x in dialogue)

beats = retrieve_layer("shortform_beat", "第一集每十秒获得新信息，动作触发转折和结尾钩子")
assert beats and beats[0]["document_id"] == "ZH-MIT-SHORT-DRAMA-BEATS"
assert all("shortform_beat" in x["rag_layers"] for x in beats)

none = retrieve_layer("dialogue_zh", "zzzz-no-evidence-token")
assert none["status"] == "NO_EVIDENCE" and none["hits"] == []

print("8/8 retrieval tests passed")
