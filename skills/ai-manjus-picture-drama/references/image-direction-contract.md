# Atomic still-image direction contract

## 1. Still-only boundary

Generate raster still images only. Never use text-to-video, image-to-video, generative interpolation, talking-avatar video, or generative lipsync. Motion in the final MP4 must come from deterministic editing of frozen stills.

## 2. Atomic image unit

One image must express one dominant dramatic beat:

```text
image_id
story_fact_ids
start_state -> end_state
dominant_action_or_reaction
speaker_or_listener_focus
location + time + weather
characters + costume states
required props + hand ownership
camera size + angle + axis side
reference stack
forbidden content
caption clearance
```

Split the image when it asks one frame to show mutually exclusive states, sequential actions, two emotional turns, or a prop before and after transformation.

## 3. Reference stack

Attach only approved atomic references, in this priority:

1. character identity reference;
2. costume state reference;
3. location master and fixed topology;
4. hero prop reference and state;
5. composition or pose reference;
6. palette, light, weather, and texture reference.

Do not use a collage as an identity reference. Do not ask the model to copy text from a reference. Freeze recurring identities, scars, hair, costume layers, prop dimensions, entrances, fixed furniture, and screen direction before batch generation.

## 4. 9:16 composition

- Master canvas: 1080×1920 or a higher exact 9:16 multiple.
- Keep faces, hands, and plot-critical props out of crop-risk edges.
- Reserve a caption-safe lower band by composition, not by covering important detail later.
- Avoid embedding readable story text, UI values, logos, or subtitles in generated pixels; add them deterministically in edit.
- Use foreground/midground/background separation when later depth movement is planned.
- Keep eyelines and action axes stable across adjacent frames unless a neutral reset image establishes a new axis.

### Safe zones

- Keep essential visual content inside 6% of left/right edges, 7% below top, and 18% above bottom.
- Default caption box: centered within 8–92% width and 70–86% height.
- Keep platform UI risk area below 88% height empty of essential content.
- Raise captions when a critical hand, prop, face, or diegetic UI occupies the default band.

## 5. Continuity checks

Before generation, every adjacent pair must also satisfy `still-sequence-continuity.md` and pass `scripts/validate_still_sequence_continuity.py`. The image prompt must compile the pair's `carry_forward`, `changed_state`, `transition_cause`, and `forbidden_jumps`; vague phrases such as “保持连续” are insufficient.

Reject or regenerate when any frame has:

- identity, age, body, hairstyle, or wardrobe drift;
- wrong speaker/listener gaze or impossible screen direction;
- extra/missing fingers, merged hands, unowned props, or prop state discontinuity;
- location topology changes, blocked exits, floating furniture, or contradictory time/weather;
- pseudo-text, watermark, unintended logo, or accidental captions;
- anatomy or physics severe enough to distract from the beat;
- a “beautiful” composition that hides the required story fact.

## 6. Permitted editorial motion

Use movement to guide attention, not to simulate generated acting:

- light push-in or pull-out, normally 3–8% scale over a held beat;
- restrained pan within crop headroom, normally under 6% of frame width/height;
- two- or three-plane depth separation with subtle parallax and fixed masks;
- mild deterministic depth-of-field shift between already-separated focal planes;
- static hold when evidence, facial reaction, or caption reading needs time.

Forbid rubbery warps, face deformation, invented mouth motion, moving limbs, generative in-between frames, or camera travel that reveals pixels absent from the source image.

## 7. Transitions

- Default to hard cuts for action, reaction, and dialogue turns.
- Use short dissolves for time passage, memory, or emotional carry only.
- Use motivated wipes/occlusions only when an on-screen object supplies the wipe.
- Reset geography with an establishing or neutral insert before crossing an axis.
- Do not hide missing story beats with flashy transitions.
