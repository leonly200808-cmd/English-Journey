# UI and Interaction Guidelines

## Design direction
- Mobile-first, using Apple Human Interface Guidelines as a usability reference.
- Clear Chinese interface for beginners; English for learning content and examples.
- Calm Cambridge riverside watercolor/storybook visual identity.
- Keep Leon, Emma, Cambridge college buildings, river, and punting imagery consistent.
- Do not introduce unrelated icon packs or a conflicting illustration style.

## First-launch character choice
- Show a focused, welcoming first-launch choice before the learner enters the app: 男生角色 / 女生角色. Make both choices equally clear and visually balanced; do not preselect one.
- Explain briefly that this selects the story protagonist and the default English teacher, not an irreversible account identity.
- 男生角色：opening protagonist Leon; in-app teacher Emma.
- 女生角色：opening protagonist Emma; in-app teacher Leon.
- Save the selection and reuse it on subsequent launches. Provide a later settings entry to change it.
- The opening scene for both variants is the Tiananmen / Chinese-totem scene with the ink-wash painting. Preserve the established watercolor/storybook visual direction and the consistent Leon/Emma character designs.

## Navigation and layout
- Four primary destinations: 首页、学习、成长、我的.
- Respect safe areas and provide predictable back navigation.
- Avoid unnecessary nested pages and horizontal scrolling.
- Keep touch targets at least 44 points where practical.
- Do not duplicate progress information across dashboard cards.

## Interaction state contract
All controls need visible default, pressed/focused, selected, disabled, success, and error states.
For assessment answers, selection state and evaluation state are separate. A selected answer remains visibly selected after evaluation. Correct/incorrect feedback must not erase or obscure the user's selection.
Apply consistent rules to single-choice, multiple-choice, settings, and forms.

## Teaching feedback
Explain errors in simple Chinese, retain the relevant English sentence, limit feedback to two or three important corrections, and avoid explaining already-correct sentences unnecessarily. Keep audio guidance and visible teaching points synchronized.

## Visual assets
The approved Cambridge riverside master visual is the source of truth for illustration quality, character identity, and palette. Reuse or faithfully derive assets from it where available.


## Character onboarding implementation
- The initial choice must be persisted as an experience preference, not copied into the learner's gender field.
- The UI must wait for the authenticated profile to load before deciding whether onboarding is complete.
- Profile edits and character preference changes must update only the signed-in user's profile.
- Until approved master-KV character assets are wired in, use restrained text-based choices rather than substitute or generated character portraits.
