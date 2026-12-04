---
name: ip-drama-adapter
description: Create or revise an authorized novel-IP vertical-drama episode with complete viewer information, causal beats, stable dialogue IDs, asset requirements, and subtitle source. Use for the STORY_LOCKED stage before assets or prompts.
---

# IP Drama Adapter

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

Own only the `STORY_LOCKED` stage. Do not write image/video prompts or solve provider constraints.

## Minimal input

Read authorized source text, `项目圣经与共享资产.md`, `授权与发布状态.md`, and the total controller's director-narrative rules. If authorization is missing, label work `内部预制作，禁止发布`.

When the causal chain, scene entrance, episode setup, or dialogue mechanism remains weak after the first draft, invoke `screenplay-director-rag` with that specific problem. Retrieve at most five licensed examples, adopt at most two abstract mechanisms, and record their `source_id`; never borrow source characters, settings, lore, or continuous dialogue. RAG evidence may improve presentation but cannot override the authorized source facts.

## Required output

Write `E##_剧本与台词.md`, `E##_字幕源.csv`, `E##_信息账本.csv`, `E##_戏剧节拍表.md`, `E##_资产需求.csv`, and `E##_故事验收.json`.

## Story lock checks

1. Build the complete causal chain: situation/background → trigger → goal and motivation → obstacle/risk → choice → result → hook/foreshadowing.
2. Assign `FACT-E##-###` to every fact that changes goal, location, relationship, rule, risk, or result. Record prerequisite, first visible/audible evidence, latest comprehension time, and later use. A hook does not compensate for missing background or result.
3. Run the delete-bible test: a first-time viewer using only this episode can explain who, what happened before, why now, what the protagonist wants, what blocks them, what changed, and what question remains.
4. Give every audible human/system/radio/narration line one `DIA-*`; the CSV is its only text source.
5. Bind every character, costume, main/action location, vehicle, continuity prop and voice to an existing ID/version. Put unresolved assets in `E##_资产需求.csv`; never hide a new scene in prose.
6. End each scene with goal, conflict, visible action, changed state and `DIA-*`. Estimated speech must fit the planned duration.
7. Pass the separate watchability gate: visible goal, active opposition, strategy change, costly choice, visible consequence and earned hook. Every 5–8 seconds changes story state; adjacent beats connect with “所以/但是”, not a chain of “然后”.
8. Prefer action/reaction and character conflict over explanation. Narration cannot carry background + goal + result; system/recordings cannot repeatedly replace live dramatic interaction. Reject episodes that are understandable only because explanatory audio reads the synopsis.
9. Assign every fact to its natural perceiver. Visible discoveries belong first to picture and character reaction; the protagonist speaks attitude, inference or choice. Reserve system lines for machine-only knowledge and narration for otherwise undramatizable background. Reject redundant lines that merely describe an already obvious image.
10. Build a scene-entry chain whenever the protagonist changes location or enters an ongoing situation: `prior activity → reason for arriving → threshold action → first heard/seen cue → attention/reaction → entry into conflict`. The chain may use two or three short visual beats and a J-cut instead of explanatory dialogue, but it cannot jump from travelling/working directly to strangers already mid-conflict. Register any vehicle, exterior, doorway, delivery object, or receiver needed by the chain as an asset before Story lock.
11. Treat source dialogue as behavioral evidence, not text to copy. Preserve transferable exchange mechanics such as who initiates, who deflects, how a price is tested, when someone withdraws, interrupts or changes strategy, and which visible action creates the next reply. Then replace the source characters, facts, objects and wording with this project's truth. Write the whole scene in a free creative pass before running diagnostics; do not compose from a line-by-line compliance matrix.
12. Before Story lock, do one light table read using only speaker names, dialogue and indispensable action beats. Fix only lost facts, broken behavior, unclear references and lines that are genuinely unsayable or incomprehensible. Sentence length, pauses, interruptions and punctuation are performance choices, not quotas: never impose a short-line ratio, character-count ceiling, pause density or mandatory response pattern. Allow long and short turns, partial answers, overlap and silence when they remain clear in context. Reject legal-summary, appraisal-report, synopsis, slogan and audience-briefing phrasing unless the character and situation motivate it.

`E##_故事验收.json` contains only input hashes, separate completeness/causality/watchability/DIA/asset checks, unresolved items, approval and artifact paths. A cold-viewer result must come from a reviewer that did not author the script; author-written recap is a prediction, not evidence. Set `approved=true` only when all checks pass; otherwise return to Story.
