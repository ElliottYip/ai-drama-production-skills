# AI Drama Production Skills

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). **Engineering check** 2026-12-03 (Los Angeles), covering suite contracts and component regression scripts. Run `make verify` at the repository root. Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

A ten-skill workflow connecting story adaptation, storyboards, character assets, audio, generation, quality review and editing. Explicit inputs and checks keep production decisions traceable.

[中文](README.md) · **English**

Maintained and refined by Yilun Ye through practical project work. Existing source notices and licenses remain attached to the relevant material; see [NOTICE](NOTICE.md).

## What it covers

- Lock scripts, dialogue, assets, voices and first frames before generation.
- Separate preparation, provider execution and media admission checks.
- Choose a full workflow, lighter mode, human review gates or still-image drama.
- Record model observations and rework evidence against input versions.

## Workflow

Story → Storyboards and assets → Audio and first frames → Generation → QC → Editing

## Get started

Install the dependencies below, then copy the skill folders. Back up existing skills with matching names, and keep suite members as siblings.

```bash
git clone https://github.com/ElliottYip/ai-drama-production-skills.git
cd ai-drama-production-skills
mkdir -p ~/.codex/skills
cp -R skills/* ~/.codex/skills/
```

Start a new session and try:

```text
Use $ai-manjus-production to prepare a 60-second vertical episode from a story I am authorized to use. Prepare the script, dialogue, storyboard, assets and voice plan before generation and quality review.
```

## Requirements

Install the ten skills as sibling directories. Most contract checks use Python 3.10+; media checks require FFmpeg/ffprobe. Configure KIE, H3, Qwen3-TTS, storage and editing tools for your production path. Model weights and inference servers are not included.

[Configuration and checks](docs/USAGE.md)

## Included skills

- [ai-manjus-production](skills/ai-manjus-production/SKILL.md)
- [ai-manjus-production-lite](skills/ai-manjus-production-lite/SKILL.md)
- [ai-manjus-production-human-gates](skills/ai-manjus-production-human-gates/SKILL.md)
- [ai-manjus-picture-drama](skills/ai-manjus-picture-drama/SKILL.md)
- [ip-drama-adapter](skills/ip-drama-adapter/SKILL.md)
- [live-action-prompt-director](skills/live-action-prompt-director/SKILL.md)
- [drama-generation-controller](skills/drama-generation-controller/SKILL.md)
- [drama-qc-gate](skills/drama-qc-gate/SKILL.md)
- [vertical-drama-editor](skills/vertical-drama-editor/SKILL.md)
- [screenplay-director-rag](skills/screenplay-director-rag/SKILL.md)

examples/ contains editable task briefs; docs/ records setup, validation and snapshot provenance.

## Current version

A snapshot of the installed family on 2026-10-10: coordinator, three modes, story and prompt modules, execution, QC, editing and retrieval. Shot submission requires shot-submission-contract-v3. The branches are production modes, not obsolete copies.

[Packaging notes](CHANGELOG.md) · [Verification](docs/VERIFICATION.md)

## Scope

This is a workflow and validation toolkit, not a turnkey drama service. Generated media still needs visual review. Private production assets and full third-party screenplay collections are not included.
