# Edit, caption, export, and final AV contract

## 1. Timeline manifest

Give every timeline unit stable IDs and declare:

```text
shot_id, image_id, start, duration, story_fact_ids,
spoken_line_ids, caption_ids, ambience_ids, sfx_ids,
motion_recipe, transition_in, transition_out
```

Every required story fact must have an audible carrier and, when useful, a visual carrier. Every spoken line must have exactly one audio event and matching caption cue.

## 2. Timing

- Time images to comprehension, not a fixed slideshow cadence.
- Hold a new location long enough to orient before delivering dense information.
- Give transactions, evidence, identities, numbers, and irreversible actions dedicated reading/viewing time.
- Preserve listener breaths and reaction beats; do not accelerate speech to rescue an overfull edit.
- Start a visual change on a clause boundary or motivated SFX when possible.

## 3. Captions

- Use simplified Chinese unless requested otherwise.
- Burn or render captions deterministically; never generate them inside images.
- Keep exact text/order/ownership equality with final spoken audio.
- Use high-contrast type with outline or background plate; avoid decorative fonts.
- Default to no more than two lines and a comfortable mobile reading rate.
- Keep captions inside the safe zone defined in the image contract; never cover faces, hands, evidence, or critical UI.
- Identify offscreen/phone/system speech when the source would otherwise be ambiguous.
- Reject clipping, missing punctuation that changes meaning, orphaned one-character lines, unreadable overlaps, and uncaptioned consequential speech.

## 4. Audio mix

- Preserve locked speaker identity and normal-speed intelligibility.
- Maintain continuous motivated ambience across image changes within one location.
- Sync action SFX to the implied contact or transition; preserve perspective across cuts.
- Avoid clipping, pumping, abrupt room-tone changes, or speech masked by effects.
- Keep BGM absent unless the user explicitly approved a documented cue.

## 5. Final independent review

Use three separate cold passes. Do not expose source text, synopsis, image prompts, manifests, or creator recap to the reviewer.

### Silent pass

Check 9:16 composition, identity and prop continuity, geography, atomic beat clarity, caption completeness/readability, safe zones, permitted motion, depth artifacts, transitions, pseudo-text, and technical corruption.

### Listen-only pass

Play the final audio without picture or captions. Require the reviewer to reconstruct protagonist, situation, today-trigger, goal/motive, obstacle, failure cost, irreversible choice, result, and hook; identify speakers and first confusion timestamp. Missing core causality, result, wrong speaker, unknown language, or undeclared speech is blocking.

### Full-AV pass

Watch and listen at normal speed without pausing. Confirm:

- result occurs before hook;
- picture, speech, caption, ambience, and SFX agree;
- speaker attribution and locked voices remain stable;
- captions equal actual audio and remain readable;
- motion and transitions support rather than obscure comprehension;
- no missing, duplicate, truncated, or extra scene/line;
- duration, 9:16 export, codecs, loudness, authorization label, and file integrity are valid.

If a modality cannot actually be observed, mark it `not_observed`; do not infer it from files or metadata. A final release cannot PASS without an actual continuous full-AV review.

## 6. Blocking policy

Block promotion for:

- missing protagonist motive, today-trigger, failure cost, irreversible choice, result, or hook;
- a story that fails listen-only comprehension;
- wrong or drifting speaker voice, unknown language, extra/missing speech, or caption mismatch;
- missing/duplicated/reordered story beat;
- wrong core identity, prop, location, or impossible geography;
- severe anatomy, masking, unsafe captions, unreadable evidence, corrupt export, or watermark;
- use of any generative-video or image-to-video output.

Assign each failure to exactly one owner: Story, Assets, Image Direction, Audio, Edit, or QC. Taste-only notes remain advisory.

## 7. Promotion receipt

Record candidate hash, duration, dimensions, frame rate, audio format, spoken/caption set equality, silent result, listen-only result, full-AV result, blocking issues, owners, reviewer IDs, and `approved`. Approve only when every required modality has observed evidence and blocking issues are empty.
