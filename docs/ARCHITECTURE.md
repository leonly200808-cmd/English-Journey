# Architecture

## Goals
- Separate presentation, API transport, application use cases, domain rules, persistence, and infrastructure.
- Keep the application local-first and avoid paid cloud AI dependencies in the core.
- Make authentication, authorization, learning rules, and progress deterministic.
- Keep persistence replaceable so the application can be completed before choosing the final database.

## Selected stack
- Frontend: React, TypeScript, Vite.
- Backend: Python 3.12+, FastAPI, Pydantic.
- Development persistence: small local JSON file behind a storage adapter; no database engine or schema is created.
- Final persistence: SQLite, introduced only after core application features and data contracts are stable.
- Tests: pytest/httpx and frontend type/build checks.

## Persistence migration rule
All API routes and domain logic must use the storage interface, never access JSON files or SQL directly. During development the adapter stores account/session records in a local JSON file excluded from Git. When the product is feature-complete, a SQLite adapter and one-time importer will be added. The JSON adapter remains available for migration and recovery until the import is verified.

## Core domain boundaries
1. Identity and access — accounts, roles, sessions, learner profile, permanent story identity.
2. Assessment and placement — multi-format assessment, responses, evidence, placement confidence.
3. Learning plan — daily target, scenario sequence, skill coverage, adaptation history.
4. Scenario learning — scenarios, dialogue, tasks, choices/free response, feedback.
5. Evidence and review — attempts, corrections, word lookups, context, frequency, review scheduling.
6. Growth and history — daily activity, trends, history, goals; no XP/points/badges.
7. AI and voice adapters — optional local assistance; never source of truth for permissions or scoring.

## Security baseline
- Argon2 password hashing.
- Random opaque session tokens; store only token hashes.
- Server-side authorization for every private resource.
- The reserved owner identity is exactly Leon with the sole super_admin role.
- No ordinary administrator can grant, remove, or transfer super_admin.
- Keep local data, recordings, uploads, backups, and secrets out of Git.

## Delivery order
1. Stabilize account, session, and authorization behavior using the file adapter.
2. Build shared frontend shell, navigation, API client, and UI state contracts.
3. Build assessment and evidence-based initial placement.
4. Build scenario/course content and adaptive daily plan.
5. Build dialogue and task engine with integrated skill coverage.
6. Build listening, speaking, reading, writing, pronunciation, and review workflows.
7. Build growth/history, local AI/voice adapters, backup/restore, and packaging.
8. Only after feature completion, design the final SQLite schema and import the JSON data.
