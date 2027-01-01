# Cambridge Campus Story World

Status: implementation direction for the four existing home entry points.
Authority: subordinate to Product & Experience Whitepaper v2.1 and the "创用成长" teaching execution archive v1.1. This document does not override either source.

## 1. Product model

The four entries are persistent places in one shared campus world, not four fixed casts or four isolated courses:

- College Library — study, research, reading, quiet collaboration, finding resources, borrowing and returning materials.
- College Café — ordering, choosing a seat, meeting people, everyday conversation, resolving misunderstandings, making plans.
- College Classroom — lessons, instructions, asking for clarification, pair/group work, presentations, feedback and after-class conversations.
- Cambridge Campus — navigation, landmarks, societies, events, walks, invitations, meeting arrangements and campus life.

A place supplies context and affordances. It must not dictate a permanent character pairing or a single repeated topic. The same character may reappear in different places; temporary characters (librarian, barista, tutor, classmates, visitors) may enter when the story needs them. The learner remains the protagonist and must make meaningful decisions and produce their own language.

## 1A. Four recurring student characters

All four characters are current students aged approximately 18–20. They share the same campus world; no one is a teacher or a full-time professional.

- **Leon** — young male student and one of the two possible learner protagonists. Warm, natural, clear, friendly, and lightly energetic.
- **Emma** — young female student and the other possible learner protagonist / peer partner. Bright, kind, warm, lively, and patient.
- **Venus** — confident, upbeat, expressive student with a distinct, lively presence. Her dialogue should feel spontaneous and spirited, not like a second Emma.
- **Clara** — elegant, mature, cool-headed, independent, and self-possessed, with a restrained, slightly aloof presence rather than an openly bubbly manner. She is a senior-year student aged approximately 18–20, still studying while completing an internship; she is not a graduate or full-time professional.

Voice identity is part of character identity: use modern standard British English for all four, with stable, clearly distinguishable voices, natural conversational pauses and emphasis, and no theatrical announcer delivery.

## 2. Story continuity

Stories may cross locations. A person, question, plan, object or unresolved situation can carry from one place to another. Example: meet a new classmate in the classroom, continue the conversation at the café, prepare a project in the library, then meet at a campus event. Cross-location continuity is optional and should be used when it adds meaning, not forced into every lesson.

Each story episode should define:
- place and specific sub-location;
- immediate communication purpose / problem;
- participating characters and their story roles;
- what the learner must decide, ask, explain or create;
- target language functions and knowledge points;
- evidence opportunities across relevant skills;
- a meaningful outcome or learner-created artifact;
- optional later transfer task in another place.

## 3. Apply 创用成长 v1.1

The story layer motivates and contextualizes; the learning engine decides what to teach and how to verify it. Do not mistake changing the character, image or setting for genuine practice variety.

Compose the six training modes as needed:
1. Listen for meaning and details.
2. Notice vocabulary, grammar and communicative functions in natural language.
3. Imitate or retell when useful, without treating imitation as independent mastery.
4. Adapt the expression by changing people, places, time, information or intention.
5. Use English to solve the story's actual problem and express personal choices.
6. Retrieve language later, without immediate prompts, and review at spaced intervals.

Use the spiral progression selectively: first contact → comprehension → imitation → active recall → flexible use → transfer → long-term retention. A lesson need not mechanically include every stage.

## 4. Self-expression and creative output

Give the learner space to speak first. Accept a simple English attempt, keywords or supported bilingual start when appropriate. Guide through graduated scaffolding (context clue → keywords → sentence frame → example), then remove support as evidence improves.

Episodes should lead to a small authentic output where appropriate: a spoken response, personal opinion, plan, explanation, dialogue, short note or solution. The learner's own choices should shape the result. Finish with learner-led reflection when useful: what they meant, what expression they discovered, what remains unclear and how they might say it next time. Later verify transfer in a changed task.

## 5. Assessment and evidence

Keep the seven skills separately measurable: vocabulary, grammar, listening, speaking, reading, writing and pronunciation. Combine them naturally only when the activity warrants it; never force all seven into one task. Distinguish recognition, comprehension, imitation, unaided recall, flexible use, cross-context transfer and long-term retention. Completion, one correct answer or read-aloud imitation alone does not establish mastery.

Feed evidence back to the learner model and future course selection. Adapt hint level, language complexity, speaking rate, dialogue length and task freedom to demonstrated ability. Rotate task forms for a recurring weak point; do not repeat the same question format as punishment. Daily 60 minutes is a flexible design target, never a requirement or a reason to pad lessons.

## 6. Page and image system

The home page keeps its four existing entry points and approved navigation. Each entry uses a distinct, large, wide scene illustration that identifies the place. Inside a place, episode cards or story headers may use images for the specific sub-location (e.g. café counter, window seats, library stacks, group-study table, seminar room, courtyard, riverside path). These are environment images only; do not invent, regenerate or replace approved character artwork.

Image rules:
- store approved, optimized, high-resolution local assets in `frontend/public/assets/scenes/`;
- use stable local paths, not temporary external URLs;
- keep the established bright, detailed Cambridge digital-watercolor/storybook look and palette from the approved master KV;
- keep learning-page backgrounds subtle and low-contrast, with content on a clear light surface;
- use responsive crops and meaningful alt text; do not stretch images or use one generic image for every place;
- if an image has not been approved or committed, show a deliberate neutral fallback rather than a broken image.

## 7. Current implementation sequence

1. Audit the existing four scenario IDs, their dialogue/task alignment, entry-point routing and image references.
2. Establish a reusable place/episode content schema without binding places to fixed characters.
3. Expand the four existing storylines with authentic, varied episodes and purposeful learner outputs; preserve task/dialogue alignment and answer-key privacy.
4. Connect each home entry and lesson header to its own local scene asset.
5. Add regression tests for scene routing, distinct scene content, flexible character roles, translation alignment, task/dialogue counts and evidence semantics.
6. Run targeted backend tests, full backend tests and frontend production build; then check GitHub Actions. Mac/iPhone visual and interaction acceptance remains separate.

No pull request is merged by this work. No character artwork is generated or altered.
