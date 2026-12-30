# Learning Interface Direction

## Core visual principle
The learning experience is a character-led illustrated story, not a dashboard of text rows and long rectangular buttons. The learner should feel that Leon or Emma is present in the scene and that their classmate is speaking directly to them.

## Screen composition
1. **Story scene first, but visually quiet**: use Cambridge campus environments in the same refined, bright digital-watercolor/storybook style as the approved master KV. Keep the background low-contrast, softly detailed, and restrained; it must never compete with dialogue, vocabulary, or choices. Put learning content on clear, light surfaces. Vary campus locations by scenario while preserving one cohesive style. Use only approved master-KV character artwork and approved scene assets. Do not synthesize substitute faces, generic avatars, emoji characters, stock art, or a different illustration style. The protagonist and peer companion must match the approved master KV.
2. **Dialogue as speech bubbles**: English dialogue is the visual focus inside a rounded speech bubble. Put the concise Chinese meaning beneath it, not in a dense paragraph. A small circular audio control sits with the speaking character/bubble. Spoken audio and visible text must represent the same utterance.
3. **Words are tactile objects**: important words appear as individually tappable word chips inside or directly below the bubble. Tapping reveals Chinese meaning, phonetic transcription, and immediate pronunciation playback. A lookup is learning evidence, not a decorative tooltip.
4. **Choices are scene objects**: use compact illustrated/rounded choice tiles, circular or organic forms, and small visual prompts. Do not use full-width long bars for every answer. Keep the selected state visibly highlighted; show correctness feedback separately so selection never disappears.
5. **Learning is a short story sequence**: each interaction advances a real scenario (notice → listen → respond → follow-up → reflect), not a static form or repetitive “try again” page. Leon and Emma are classmates and reciprocal practice partners, never teachers.
6. **Motion is purposeful**: subtle entrance, bubble appearance, word emphasis, and scene transitions can guide attention. Respect reduced-motion settings and never add distracting gamification.
7. **Mobile-first layout**: safe-area aware, no unintended page overflow, readable type, accessible controls, and generous touch targets. Keep the four destinations: Home, Learning, Growth, Me.

## Teaching behavior
- Real prompts and expected learner responses are in English; beginner instructions and feedback are in Chinese.
- Keep spoken dialogue and on-screen key points synchronized.
- Adapt audio speed and task difficulty to observed level.
- Correct answers receive no unnecessary lecture. Feedback focuses on at most two or three high-value points.
- Do not add XP, points, badges, levels, streak pressure, or reward popups.
- The seven learning competencies stay integrated into meaningful scenarios rather than separate top-level modules.

## Asset integration gate
The exact approved master KV and any approved character cut-outs must be present in the repository before the character-led scene can be considered visually complete. The current UI scaffold deliberately reserves a subdued campus-scene area and does not draw substitute characters or claim to contain the final KV-derived background. The real background image must be integrated from an approved source asset when available. Replace the scaffold only with assets extracted from or explicitly approved against the master KV. Do not generate or search for replacement character images.

## Current scaffold status
- A first interactive dialogue-and-response screen exists to validate hierarchy: scene region, character dialogue bubble, word chips, speech playback, optional hint, visually distinct answer choices, persistent selection, and separate feedback.
- Its scene artwork area is intentionally a non-character placeholder until the approved source art is integrated.
- The sample browser speech control is a prototype only; production audio must use the app's chosen speech/audio service and verify availability on supported iOS browsers.
- The sample answer interaction is front-end demonstration data, not yet connected to lesson APIs, evidence persistence, or adaptive planning.
