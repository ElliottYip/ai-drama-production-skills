# Still-sequence continuity contract

## Purpose

Make adjacent stills read as one causal scene rather than unrelated illustrations.

## Required per-image fields

- `image_id`, `scene_id`, `story_fact`, `time_range`
- `location_id`, `character_ids`, `prop_state`
- `screen_positions`, `gaze_targets`, `camera_position`, `screen_direction`
- `entry_state`, `captured_instant`, `exit_state`
- `source_asset_ids`, `prompt`, `negative_constraints`

## Required adjacent handoff

- `from_image`, `to_image`
- `continuity_mode`: `same_scene_progression`, `reaction_cut`, `insert`, `travel_bridge`, `time_bridge`, or `hard_reveal`
- `carry_forward`: visible people, positions, props, weather/light, damage/wetness, and knowledge state that must persist
- `changed_state`: the one motivated change shown next
- `transition_cause`: action, line, sound, or edit cue that causes the next image
- `audio_bridge`: ambience/SFX/dialogue/narration that spans or motivates the transition
- `forbidden_jumps`: unmotivated teleport, flipped axis, duplicated action, vanished prop, wardrobe/identity drift, unexplained time/location jump

## Bridge rule

A new location is not established by a label alone. Use a travel/arrival/threshold image, or an audiovisual cue whose source and timing make the relocation unmistakable. When a character goes from cart to antique shop, possible beats are road travel, parking/stepping off, shop exterior/threshold, then observing the ongoing transaction.

## Static-state rule

An image captures one coherent instant. Do not prompt a still to show an object both being placed and already removed, or a character simultaneously entering and seated. Split incompatible action phases into separate images.

## Validation

Run `scripts/validate_still_sequence_continuity.py`. Passing validates schema and adjacency, not image pixels; generated images still require visual QC against the contract.
