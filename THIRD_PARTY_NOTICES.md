# Third-party speech components

## OpenPronounce 1.1.0

- Purpose: local English phoneme-level pronunciation assessment.
- Upstream: https://github.com/OpenPronounce/OpenPronounce
- Licence: GNU Affero General Public License v3.0 or later (AGPL-3.0-or-later).
- Runtime: installed locally into `backend/.local/openpronounce-venv` and invoked as a separate command-line process; upstream source is not copied into this repository.
- Model selected: `OpenPronounce/wav2vec2-base-phones-en`, a compact English phone recognizer.
- Network behaviour: model weights are downloaded once during local setup. Runtime analysis uses fast mode, which skips remote TTS synthesis and word transcription; the learner's recording stays on the Mac.

The English Journey repository is public source. Keep this notice and the upstream licence information with any redistribution of the local speech component. Review the upstream licence before any future closed-source distribution or commercial packaging.
