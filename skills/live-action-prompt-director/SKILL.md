---
name: live-action-prompt-director
description: Convert an approved vertical-drama episode script into shared-asset-aware live-action storyboards and KIE/H3 prompt sheets. Use when an AI drama needs image, video, or first-frame prompts that must preserve fictional character identity, wardrobe, locations, props, and dialogue IDs across episodes.
---

# Live-Action Prompt Director

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

Own only `DIRECTION_LOCKED`. Do not rewrite the locked story or dialogue and do not submit generation jobs.

## Minimal input

Read the approved story receipt, locked script, information ledger, QC-passed asset registry, style package, and shot/audio contracts. Refuse direction if any required `CHAR/COST/LOC/PROP/VOICE-*` does not resolve to a versioned master.

## Required output

Write `E##_叙事控制表.md`, `E##_空间连续性表.csv`, `E##_镜头清单.csv`, `E##_H3适配包.md`, `E##_桥接镜头清单.csv`, and `E##_导演验收.json`.

## Direction lock checks

1. Map every `FACT-*` and story beat to at least one visible/audible shot; no required fact may exist only in production notes.
2. Each shot has one primary beat and declares viewer knowledge before/after, start/end state, one action, cut-safe tail and cause/effect link to adjacent shots.
3. Bind every shot to versioned master assets. Main/action locations always require `LOC-*`; declare layout zone, camera axis, time/weather and state. Prompts cite IDs first and describe only shot-specific deltas.
4. Select exactly one speech route per shot: visible reference audio, offscreen/radio/narration post audio, native text speech, or no speech. Reference-audio prompts never repeat the line text; post-audio characters remain closed-mouth.
5. Declare `DIA-*`, voice, exact audio file placeholder, ambience/SFX/bridge IDs, expected speech window and editorial tail. Preserve constant natural ambience under dialogue unless a designed transient masks it.
6. If adjacent end/start states do not connect, add a purposeful `BRG-*` before generation; do not ask the editor to invent story information later.
7. For vehicles, buildings, tunnels, doors, action geography or inside/outside cuts, require a versioned `GEO-*` contract with subject dimensions, clearance, topology, driving position, movement path and screen direction. Reject impossible scale, unexplained teleportation, interior controls placed outdoors and layout changes between shots.
8. A location asset is not locked by a beauty frame alone. Create one global topology index, then two versioned top-down contracts for every generated shot/coverage angle: `GEO-START-E##-S##-*` and `GEO-MOTION-E##-S##-*`. `GEO-START` is a single-instant 0-second diagram for still-image generation: it contains only start positions, body/eyeline directions, key-prop positions, camera position/view cone, zones/boundaries and axis lock. It must contain no movement arrow, end position, action sequence, before/after panel, or prose describing what happens later. `GEO-MOTION` contains end positions, actor/camera paths and action beats and is used only by previs and video prompting. The exact `GEO-START` PNG—not only its text description—must be uploaded beside approved masters for every first-frame request; generation logs record its path and hash. A first-frame request that received `GEO-MOTION`, a combined start/end diagram, or no `GEO-START` is invalid even if the output looks plausible.
9. A blocking diagram locks geography, not portrait posing. For every first frame declare `dramatic_task`, `attention_target`, `body_orientation`, `eyeline_target`, `camera_motivation`, `foreground_midground_background`, and `off_axis_angle`. Characters normally face the person, object, door, path, or task they are attending to; they do not default to facing the audience, presenting props to camera, standing frontally, or making direct eye contact with the lens. Prefer profile, over-shoulder, three-quarter back, dirty single, or motivated POV when those better express the beat. Reject poster-like lineups, product-demo phone poses, symmetrical staging without dramatic cause, and frames in which every face is exposed merely for identity visibility.
10. Stage important information as a subjective reveal: establish what the character can see, show the discovery, hold a readable reaction, then let dialogue express interpretation or decision. Do not let narration/system audio bypass the protagonist's discovery beat. Record `fact_owner`, `perceiver`, `reveal_shot`, `reaction_shot` and `action_consequence` for each major fact.
11. Treat the first-frame instant as a separate state from the whole-shot action. For every boundary-crossing shot, encode `first_frame_state` in `GEO-START` and `end_state`/path in `GEO-MOTION`, including each actor's exact zone/boundary side, crossing actor and direction, and the stationary actor's side. Never expose the end state or movement path to a still-image model. A result in which the entrant is already inside or the host is outside is not a stylistic variation; it is a topology failure. Before locking a first frame, require a pixel-observation receipt that reports these fields plus `single_moment=true`, `duplicate_actor_count=0`, `split_panel=false`, `production_equipment_visible=false`, and `future_action_already_completed=false`.
12. For video motion across a boundary, translate `GEO-MOTION` into observable screen evidence rather than semantic zones alone: lock visible body/vehicle orientation, screen-motion direction, camera motion, how a stable background anchor grows or recedes, the final boundary state, and explicit forbidden reverse motion. Example: “the actor and trolley keep facing the retreating camera; the exterior doorway remains behind and recedes; never pivot, reverse, or cross outside.” A motion arrow in a planning diagram is not proof the video model will infer the intended direction.
12. Treat contact sheets as QC documents, never as provider references. Before first-frame generation, derive atomic references: one identity-consistent character view per visible actor, one camera-matched location view, and one state-specific view per key prop. Do not upload character turnarounds, location multi-angle boards, before/after prop sheets, or any image containing panels, dividers, repeated identities, labels, arrows, or multiple time states. Their layout leaks into the result as split screens, duplicate actors, or time compression. Record every atomic crop and hash.

The director receipt records coverage of FACT, story beats, asset resolution, continuity, audio routes and bridges. Only `approved=true` advances to Audio/Generation.
