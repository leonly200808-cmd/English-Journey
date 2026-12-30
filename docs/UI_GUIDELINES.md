# UI and Interaction Guidelines

## Visual identity
- The approved Cambridge riverside master key visual is the single source of truth for the product's visual identity.
- Match its refined, bright digital-watercolor/storybook illustration quality, established Leon and Emma identities, Cambridge blue/gold/cream palette, and soft daylight.
- Do not introduce unrelated illustration styles, generic icon packs, or substitute character artwork.
- Use only approved master-KV assets or faithful derivatives where available. If an asset is unavailable, use a restrained placeholder rather than inventing a character or a conflicting illustration.
- Campus backgrounds should remain subtle, low-detail, and low-contrast. They must not compete with lesson text, dialogue bubbles, or answer choices.
- Keep learning content on clear, light surfaces. Vary campus locations by scenario while preserving one cohesive visual style.

## Language and teaching feedback
- Use clear Chinese for navigation, instructions, hints, and explanations.
- Keep learning dialogue, task prompts where appropriate, and expected answers in natural English.
- Explain mistakes in simple Chinese and retain the relevant English sentence.
- Limit feedback to two or three important corrections at a time.
- Do not explain an already-correct sentence unnecessarily.
- Keep spoken guidance and visible key points synchronized.

## First-run identity and opening animation
- Present the permanent gender/story-identity choice during first-run setup, before entering the main app.
- Explain the consequence clearly and require explicit confirmation before saving.
- Male learner: Leon is protagonist; Emma is his classmate and peer practice partner.
- Female learner: Emma is protagonist; Leon is her classmate and peer practice partner.
- Neither character is a teacher or tutor; they are classmates of equal status.
- The choice is saved once and cannot be changed, reset, or switched. Do not provide a later identity-switch setting.
- Immediately after the identity is saved, play the matching approved opening-animation version and automatically enter Home when playback ends.
- In `我的`, provide an `开屏动画` entry that replays the already-saved version. Replay must not ask for identity again or change the saved choice; playback completion returns to Home.
- Until approved animation media is integrated, do not fake playback or claim that either entry point is complete.

## Navigation and layout
- Use a mobile-first layout informed by Apple Human Interface Guidelines.
- Respect device safe areas and provide predictable back navigation.
- Keep touch targets at least 44 points where practical.
- Avoid unnecessary nested pages and horizontal scrolling.
- Avoid duplicating the same progress information across multiple dashboard cards.
- Keep the primary navigation concise and consistent.

## Interaction state contract
Every interactive control must have clear default, pressed/focused, selected, disabled, success, and error states as applicable.
- Selection state and evaluation state are separate.
- After a learner selects an answer, keep that answer visibly highlighted even after evaluation.
- Correct/incorrect feedback must not erase or obscure the selected answer.
- Use the same state rules for single-choice, multiple-choice, and settings choices.
- Provide immediate visible feedback for taps and actions; do not leave controls that appear interactive but do nothing.

## Learning interactions
- Tapping a vocabulary word should expose its Chinese meaning and phonetic transcription and play its pronunciation immediately.
- Word lookups should retain the word, context, and lookup frequency as learning evidence.
- Audio controls must clearly indicate what will be played and provide a visible response when activated.
- Adapt audio speed and task difficulty to demonstrated learner ability.
- Do not present unimplemented scoring or pronunciation-analysis claims as working features.

## Accessibility and reliability
- Use semantic controls and accessible labels.
- Ensure text/background contrast remains readable over all scene backgrounds.
- Keep phone touch targets comfortably usable.
- Provide loading, empty, success, and error states for asynchronous operations.
- Never represent a prototype or preview-only route as a complete, backend-connected learning experience.
