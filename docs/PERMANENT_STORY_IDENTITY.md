# Permanent Story Identity Onboarding

## Implemented in this branch
- Authenticated learners select male or female during their first signed-in session.
- The selection is shown in a separate confirmation step before saving.
- The server derives the protagonist/peer mapping: male = Leon protagonist + Emma peer; female = Emma protagonist + Leon peer.
- The identity is stored on the authenticated account and can be read only through that account's session.
- The write operation is one-time and atomic; later attempts return HTTP 409. There is no administrator override endpoint.
- Dialogue alignment follows the saved protagonist so the learner's lines use the learner-side presentation regardless of the selected route.

## Explicitly not claimed
- The opening animation is not included. The UI does not play a fake animation or unrelated placeholder; it clearly tells the learner that the approved animation media is pending.
- This branch has not been run on the user's Mac/iPhone. GitHub Actions runner allocation has previously failed before workflow steps; automated test success is not claimed.

## Whitepaper acceptance check
- Permanent first-run identity selection and second confirmation: implemented.
- Correct reciprocal classmate mapping: implemented in server response and dialogue layout.
- Learner cannot switch identity later: enforced server-side.
- Identity data is account-scoped: regression test added.
- Matching approved opening animation after save and replay from Me: pending approved animation assets and playback implementation.
