# Prompt Adapter

## Visual prompt block

```text
[STYLE-VERSION]; fictional actor identity only; [CHAR] in [COST] at [LOC] with [PROP].
Shot delta: [ACTION], [EXPRESSION], [CONTINUITY STATE].
Camera: [FRAMING], [LENS/MOTION], [LIGHT].
Must preserve: [FACE/COSTUME/PROP/WEATHER].
Avoid: real-person likeness, text artifacts, extra fingers, plastic skin, incompatible style.
```

For generic visual prompts, do not put long spoken dialogue into the generation prompt; keep the dialogue linkage in metadata.

H3 native-dialogue exception: when the total controller assigns one short, intelligible line to H3, the final H3 prompt MUST include the exact dialogue text, speaker, voice direction, whether the speaker is on-screen or off-screen, the start time, and the required lip-sync behavior. Keep it to one short line (or two very short alternating lines) per shot and end on a closed-mouth editorial pose. This is the preferred path for H3; separate TTS is only a fallback when native audio fails or a later dub is explicitly requested. Use the fields and template in `h3-prompt-contract.md` and `h3-adaptation-package.md`.

For native video ambience, add at most two diegetic cues from `AMB-*` or `SFX-*`, e.g. `Audio atmosphere: AMB-RAIN-SERVICE-01, distant metal rain; SFX-ENGINE-IDLE-01, truck idling off-screen.` Never ask the video model to create BGM, a music bridge, subtitle timing, or final dialogue mix.

## Voice prompt block

```text
[VOICE-ID], original synthetic Chinese voice: [age band], [pitch/texture], [pace], [diction].
Performance for [DIA-ID]: [emotion/action], intensity [1-5].
Avoid celebrity imitation, real-person voice clone, exaggerated animation voice, unclear consonants.
```

Voice profiles are descriptive continuity controls, not identity claims. Use the same approved TTS voice ID per character after a sample is accepted.

## Subtitle rule

Create SRT/ASS text from the script's `DIA-*` entries. Editing may set timecodes, breaks, and emphasis but may not change words.
