---
name: ai-manjus-production-human-gates
description: Produce an authorized Chinese 9:16 AI vertical drama with the full canonical Manjus production contracts and four explicit human approval gates for story, director previs, assets/first frames, and final edit. Use when the user wants controlled checkpoints without manually operating the generation pipeline.
---

# AI Manjus Production — Human Gates

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

`canonical_parent: ai-manjus-production`

This branch changes approval policy only. Read `references/branch-contract.md`, resolve the canonical sibling as specified there, record its path/version/hash, and load all listed contracts. Machine validations run before every gate; human approval never waives a failed hard contract.

## Workflow

1. Start the wall-clock timer. Confirm authorization, source evidence, adaptation boundary, provider upload permission, output, and episode scope.
2. Adapt the source and compile the complete episode contract. Use `screenplay-director-rag` when setup, motivation, causal bridge, or dialogue lacks a strong screen example.
3. Run story cold review, then pause at **GATE-1 STORY**. Present source-to-adaptation summary, background, goal, trigger, obstacle, result, hook, key dialogue, asset ledger, and RAG evidence usage.
4. Compile shot designs, one staging/camera plan per shot, adjacent handoffs, bridge beats, audio ownership, subtitle plan, and H3 mode choice. Run `validate_intershot_continuity.py --stage plan` and blind previs review.
5. Pause at **GATE-2 PREVIS**. Present the entire episode flow, every inter-shot handoff, spatial/axis plan, proposed `continuous_extension` dependencies, and predicted model risks.
6. Generate and QC reusable assets, per-shot staging diagrams, first frames, voices, and required reference audio. Bind their IDs and hashes.
7. Pause at **GATE-3 ASSETS**. Show the approved asset ledger and every first frame with its shot-specific staging plan. Wrong identity, orientation, entrance side, prop state, or speaking role blocks approval.
8. Submit video jobs automatically. A `continuous_extension` shot waits for the prior video, extracts its **actual tail frame**, records path/SHA256/source/timecode/pixel-QC/provider-input hash, then passes `validate_intershot_continuity.py --stage submit` before submission.
9. Poll, QC, edit, mix ambience/SFX/dialogue/narration, generate safe-area subtitles, and render a complete rough cut. Run continuous AV review.
10. Pause at **GATE-4 FINAL**. Present the playable cut, story recall, audio/subtitle/continuity findings, accepted tolerances, and remaining risks. After approval, package masters and stop the wall-clock timer.

## Gate behavior

- Stop only at the four named gates or on a true blocker requiring new authority.
- Between gates, continue autonomously; do not ask the user to perform routine API, polling, extraction, editing, or QC work.
- A rejection returns to the earliest affected stage, invalidates downstream hashes/manifests, and reruns dependent validations.
- Record approver response, timestamp, approved artifact hashes, and any explicit tolerance at each gate.
