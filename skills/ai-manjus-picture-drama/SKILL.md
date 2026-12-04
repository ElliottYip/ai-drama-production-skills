---
name: ai-manjus-picture-drama
description: Produce an authorized 9:16 Chinese picture drama from source text using cinematic live-action stills, captions, Chinese voices, ambience, and sound effects without video generation. Use when the desired format is an audiobook-like image drama and textual clarity and still-to-still continuity matter more than character motion.
---

# AI Manjus Picture Drama

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

`canonical_parent: ai-manjus-production`

This is a medium branch. Resolve and record the canonical sibling path/version/hash as specified in `references/branch-contract.md`. It inherits story, evidence, asset, voice, subtitle, QC, and architecture contracts, but replaces moving-shot execution with still-sequence direction.

## Medium boundary

- H3 is not applicable.
- video tail-frame continuation is not applicable.
- Do not write motion-heavy video prompts or claim lip sync.
- A still may use deterministic pan/zoom/crop in editing, but it remains one image state.
- Continuity between images is carried by explicit state handoffs and asset/spatial binding.

## Workflow

1. Confirm authorization, source evidence, adaptation distance, provider upload permission, output, aspect ratio, and start time.
2. Compile an episode contract optimized for listening: who the protagonist is, prior situation, immediate problem, motivation, causal actions, result, and hook. Dialogue must be speakable and narration must add information rather than converse with characters.
3. Use `screenplay-director-rag` for weak setup, motivation, transitions, or unnatural dialogue. Record query/result IDs/application; never treat RAG as project truth.
4. Build the voice/line ledger and time it before images. Lock speaker, voice ID, register, speed, urgency, emotion, punctuation, pauses, line duration, subtitle segmentation, ambience, and SFX.
5. Convert the timed text into image beats. Each image must make one new story fact visually legible. Build character/location/prop masters and one image-specific staging/camera diagram for every image.
6. Write adjacent-image handoffs using `references/still-sequence-continuity.md`; run `validate_still_sequence_continuity.py`. A location jump requires a bridge image or an explicit audiovisual transition that makes travel/time change clear.
7. Generate and QC images serially by dependency. Bind approved IDs/hashes. Image prompts describe the captured instant, screen direction, gaze/action target, prop state, depth, camera position, lighting, and forbidden contradictions.
8. Generate Chinese audio from the timed ledger. Reject pseudo-Chinese, unknown language, wrong speaker, duplicated speech, clipped lines, implausible phone/radio acoustics, or emotion/tempo that contradicts the scene.
9. Edit images to the locked audio. Use continuous ambience and motivated SFX across adjacent images. No BGM by default; if used, score the whole coherent sequence rather than isolated images.
10. Render and review the complete AV output continuously. Verify story recall, line ownership, audio intelligibility, image continuity, subtitle safe area, reading time, and that visual changes arrive when the corresponding fact is heard.
11. Package the master, image/audio manifests, QC report, RAG evidence ledger, and total wall-clock duration.

## Release rule

The picture format is not permission to replace drama with exposition. Every transition must preserve state, every spoken line must have a clear owner, and the viewer must be able to retell the episode without reading production notes.
