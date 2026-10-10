#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from model_behavior_lib import DEFAULT_DB, load_records

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument("--db",type=Path,default=DEFAULT_DB)
parser.add_argument("--output",type=Path,default=ROOT/"references/model-behavior-memory.md")
args=parser.parse_args()
rows=load_records(args.db)

def render(row):
    evidence="\n".join(f"  - {e.get('project','?')} {e.get('episode','')}: {e.get('observation','')}" for e in row.get('evidence',[]))
    return f"""### {row['id']}: `{row['effect']}`

- status: `{row['status']}`
- provider/model: `{row['provider']} / {row['model_version']}`
- stage: `{row['stage']}`
- trigger: `{row['trigger']}`
- mitigation: `{row['mitigation']}`
- confidence: `{row['confidence']}`
- last_verified: `{row['last_verified']}`
- regression_test: `{row['regression_test']}`
- evidence:
{evidence}
"""

confirmed=[x for x in rows if x['status']=='confirmed']
candidate=[x for x in rows if x['status']=='candidate']
deprecated=[x for x in rows if x['status']=='deprecated']
text="""# 模型行为经验库（自动生成视图）

> 不要手工编辑本文件。真相源是 `knowledge/model-behaviors.jsonl`，由 `scripts/render_model_behavior_memory.py` 生成。
>
> confirmed 且置信度≥0.85的记录可用于 AUTO_FIX；candidate 只能触发 MICRO_TEST；deprecated 不召回。

## 使用边界

- 这里只记录模型或编译器的可复现失败。
- 正常生产流程写在合同/schema/scripts，不写成经验。
- 项目审美和偏好写在项目圣经，不进全局经验。
- 单次随机失败保留为candidate，不直接增加硬规则。

## 已确认

"""+"\n".join(render(x) for x in confirmed)+"\n## 候选\n\n"+"\n".join(render(x) for x in candidate)
if deprecated: text+="\n## 已废弃\n\n"+"\n".join(render(x) for x in deprecated)
args.output.write_text(text,encoding="utf-8")
print(f"rendered {len(rows)} records -> {args.output}")
