# Prompting image models

Write prompts as a short art-direction brief in plain sentences, not a tag soup. Modern models (gpt-image, Gemini image) follow full sentences and spatial instructions well.

## Recipe

1. **Subject and action**: what is in the picture, doing what. One main subject.
2. **Setting**: where, when, weather, time of day.
3. **Composition**: shot type (wide, medium, close-up, overhead/flat lay), camera height, where the subject sits ("left third"), where empty space goes ("clean negative space on the right for a headline").
4. **Light**: "soft morning window light", "golden hour backlight", "overcast, even light", "studio softbox".
5. **Style / medium**: "editorial photograph, 35mm, shallow depth of field", "flat vector illustration with subtle grain", "gouache illustration", "isometric 3D render, soft clay materials".
6. **Palette and mood**: name 2-4 colours (hex is fine) and one mood word.
7. **Constraints**: "no text, no logos, no watermark", "hands not visible", "plain background".

Template:

> A [style] of [subject doing action] in [setting], [time/light]. [Composition: framing, subject position, negative space]. Palette of [colours], [mood] mood. [Constraints].

## Examples

**Website hero (bakery)**
> Editorial photograph of a baker's hands dusting flour over a row of fresh sourdough loaves on a worn wooden counter, early morning, warm side light from a window on the left. Wide shot, loaves in the lower right third, soft out-of-focus bakery shelves behind, generous empty space in the upper left for a headline. Palette of warm wheat, cream and deep brown, calm and inviting mood. No text, no logos.

**Blog illustration (abstract topic: "planning your week")**
> Flat vector illustration with a subtle paper grain: a desk seen from above with an open planner, a coffee cup and a small plant, a few sticky notes. Centred composition with even margins. Palette of #264653, #2a9d8f, #e9c46a, #f4a261 on an off-white background. Friendly, uncluttered. No readable text on the notes.

**Consistent series**: generate the first image, then for the next ones pass it with `--edit` and say "Same illustration style, palette and line weight as the reference image. New scene: ...".

**Edit**
> Replace the grey overcast sky with a clear late-afternoon sky with a few soft clouds. Keep the building, people, lighting direction and colours of everything else unchanged.

## Fixing common problems

| Problem | Fix |
|---|---|
| Busy, cluttered | Name fewer objects; add "minimal, uncluttered, plenty of negative space" |
| Looks generic / stock | Add a specific detail, a specific light, a specific lens or medium |
| Text is garbled | Remove the text from the prompt and add text in HTML/CSS, or ask for at most 1-3 short words in quotes |
| Wrong aspect / subject cut off | Use `--aspect`, and say where the subject should sit |
| Colours off-brand | Give hex colours, or run a second pass with `--edit` "recolour to ..." |
| Inconsistent series | Reuse the same style paragraph word-for-word and pass a reference image |
