# Story and audio contract

## 1. Story contract

Freeze these fields before image work:

| Field | Required audience answer |
|---|---|
| protagonist | Who acts, and what is their present situation? |
| today-trigger | Why must action begin now? |
| goal | What concrete state must the protagonist achieve? |
| motive | Why does it matter personally? |
| obstacle | Who or what resists the goal? |
| failure cost | What happens if the protagonist fails now? |
| irreversible choice | What choice spends money, trust, safety, status, or opportunity? |
| result | What visibly or audibly changes before the episode ends? |
| hook | What new question opens only after the result? |

Do not count an author recap, title, production note, or future-episode promise as audience evidence. Put required facts in spoken drama or an unmistakable diegetic sound.

## 2. Audio-first writing

Write for a listener who cannot see the images:

- Make actor, target, cause, and consequence explicit when pronouns would be ambiguous.
- Prefer concrete verbs and named relationships over visual-only deixis such as “this,” “there,” or “that one.”
- Let dialogue pursue an objective: ask, refuse, threaten, bargain, conceal, reveal, decide.
- Use narration to bridge time, location, inaccessible thought, or essential visual facts—not to summarize a conflict that characters could enact.
- Do not use system messages as a substitute for character decision or consequence.
- Keep one information turn per breath. Rewrite lines that require rushed delivery.
- Preserve result-before-hook order. A hook cannot replace the episode result.

## 3. Spoken ownership

Every spoken unit must have a stable ID and exactly one route:

| Route | Contract |
|---|---|
| visible_dialogue | Visible character owns the line; frame supports who speaks. |
| offscreen_dialogue | Known character is spatially offscreen; entrance/exit or direction is clear. |
| narration | Named narrator; viewpoint and tense remain stable. |
| phone_radio_memory | Apply a motivated acoustic treatment; identify source before ambiguity. |
| system | Use only for diegetic machine facts; never for motive or emotional interpretation. |

Forbid unowned speech, duplicated speech, silent subtitles that pretend to be spoken, and narration delivered in a character voice unless explicitly intentional.

## 4. Voice lock

Create one record per recurring speaker:

```text
speaker_id, role, provider, voice_id, language, accent,
pitch_range, pace_range, energy, texture, sample_path, locked_version
```

- Use Mandarin Chinese unless the story explicitly requires another language.
- Keep identity, accent, age impression, timbre, and pace recognizable across scenes.
- Vary emotion inside the locked voice; do not change voice identity to signal emotion.
- Regenerate a drifting line from the locked recipe. Do not EQ a wrong voice into place.
- Test adjacent speakers for clear auditory distinction.

## 5. Listen-only story gate

Run before final images and again on the final mix:

1. Export dialogue/narration/phone-system speech plus essential diegetic SFX, without images, captions, or BGM.
2. Give it to an independent reviewer with no script, synopsis, image plan, or creator recap.
3. Require a free-form reconstruction of all nine story fields above, speaker attribution, first confusion timestamp, and willingness to continue.
4. Mark **REVISE** when the reviewer misses protagonist motive, today-trigger, irreversible choice, result, result-to-hook order, or attributes a consequential line to the wrong speaker.
5. Route every blocking failure to Story or Audio, never to images or captions.

The gate passes only when the story is understandable at normal playback without pausing.

## 6. Sound design

Build a continuous, motivated sound bed:

- Maintain room tone or location ambience through every scene; never leave accidental dead air.
- Add action SFX for consequential contacts, movements, mechanisms, alerts, weather, and transitions when the source exists in the world.
- Preserve perspective: distance, room, obstruction, and cut direction must match the image sequence.
- Duck ambience under speech rather than removing it.
- Use silence only as an authored beat with clear start/end intent.
- Default to **no BGM**. If the user approves BGM, document the cue, dramatic purpose, entry/exit, level, and ducking; music must not repair unclear storytelling.

## 7. Caption source

Derive captions from the final approved spoken set, not from an earlier script. Require exact equality of line IDs, text, order, and ownership after any audio revision. Caption timing must follow the audio actually used.
