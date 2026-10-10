#!/usr/bin/env python3
import hashlib
import json
from pathlib import Path


root = Path(__file__).resolve().parents[1] / "assets" / "corpus"
sources = [json.loads(x) for x in (root / "sources.jsonl").read_text().splitlines() if x.strip()]
required = {"id", "title", "admission", "rights_class", "rights_basis_url", "source_url", "techniques"}
ids = set()
for source in sources:
    missing = required - source.keys()
    assert not missing, f"{source.get('id')}: missing {missing}"
    assert source["id"] not in ids, f"duplicate id: {source['id']}"
    ids.add(source["id"])
    if source["admission"] == "full_text":
        assert source["rights_class"] in {"public_domain", "cc_by", "cc_by_sa", "apache_2_0", "mit"}
        path = root / source["text_path"]
        assert path.is_file(), f"missing text: {path}"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == source["sha256"], f"hash mismatch: {source['id']}"
        if source.get("rag_layers"):
            assert set(source["rag_layers"]) <= {"scene", "dialogue_zh", "shortform_beat"}, f"bad rag_layers: {source['id']}"
        if source.get("auto_retrieval") is True:
            assert source.get("production_scope") == "zh_vertical_short_drama", f"active source lacks production scope: {source['id']}"
    else:
        assert "text_path" not in source and "sha256" not in source
index = [json.loads(x) for x in (root / "index.jsonl").read_text().splitlines() if x.strip()]
assert index, "empty index"
assert {x["document_id"] for x in index} == {x["id"] for x in sources if x["admission"] == "full_text" and x.get("auto_retrieval") is True}
assert all(x.get("auto_retrieval") is True and x.get("production_scope") == "zh_vertical_short_drama" for x in index)
print(json.dumps({"sources": len(sources), "indexed_documents": len({x['document_id'] for x in index}), "chunks": len(index)}, ensure_ascii=False))
