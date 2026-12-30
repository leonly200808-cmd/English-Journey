# English Journey

English Journey is a free, open-source, mobile-first English-learning application designed primarily for Chinese-speaking beginners. It is intended as a long-term learning companion rather than a fixed-duration course.

## Product principles
- Teach practical English through realistic, varied everyday and campus scenarios.
- Keep navigation, instructions, and explanations in clear Chinese while learning tasks and answers use natural English.
- Integrate vocabulary, grammar, listening, speaking, reading, writing, and pronunciation into scenarios instead of creating seven separate top-level skill modules.
- Use multi-format initial diagnosis and ongoing learning evidence to adapt the learner's plan.
- Prioritize privacy, local-first operation, and user-owned learning data.
- Do not rely on XP, levels, badges, or points.

## Current foundation
- React 19 + TypeScript + Vite frontend.
- FastAPI + SQLAlchemy + Alembic backend.
- Secure account/session foundation and learner-owned profile.
- Permanent story identity mapping: male learner → Leon protagonist; female learner → Emma protagonist. Leon and Emma are classmates and peer practice partners.
- Learning data foundation: plans, assessment sessions, learning evidence, and word-review records.
- Owner-scoped APIs for learning overview, evidence capture, word lookup, and review queue.
- CI checks backend tests, database migrations, frontend type checking, and production build.

The learner-facing placement assessment, full scenario/course engine, adaptive daily plans, speech workflows, growth/history screens, and local AI/voice adapters are still under construction. Do not treat the current learning screen as a complete course system.

## Documentation
- Product requirements: [docs/PRODUCT.md](docs/PRODUCT.md)
- Architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Database: [docs/DATABASE.md](docs/DATABASE.md)
- Learning engine: [docs/LEARNING_ENGINE.md](docs/LEARNING_ENGINE.md)
- Project structure: [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
- UI guidelines: [docs/UI_GUIDELINES.md](docs/UI_GUIDELINES.md)
- Development workflow: [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- Technology stack and status: [docs/TECH_STACK.md](docs/TECH_STACK.md)

## Privacy
Never commit credentials, local databases, learner records, audio recordings, uploads, backups, or private environment files.

## License
The open-source license will be selected before the first public release.
