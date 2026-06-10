<!--
Sync Impact Report:
- Version change: [CONSTITUTION_VERSION] → 1.0.0
- List of modified principles:
  - Initial Principles defined:
    - I. Privacy & Security (NON-NEGOTIABLE)
    - II. Reliability & Accuracy
    - III. Seamless User Experience
    - IV. Cross-Platform Consistency
    - V. Modular & Testable Architecture
- Added sections:
  - Technical Constraints
  - Operational Standards
- Removed sections: None
- Templates requiring updates (✅ updated / ⚠ pending):
  - splitmate/.specify/templates/plan-template.md ✅
  - splitmate/.specify/templates/spec-template.md ✅
  - splitmate/.specify/templates/tasks-template.md ✅
- Follow-up TODOs: None
-->

# SplitMate Constitution

## Core Principles

### I. Privacy & Security (NON-NEGOTIABLE)
Financial and personal data MUST be treated with the highest level of security. All sensitive information MUST be encrypted at rest and in transit. User privacy is paramount; data collection MUST be minimal and purposeful.

### II. Reliability & Accuracy
Every split MUST be mathematically sound, transparent, and verifiable. The system MUST handle rounding errors gracefully, ensuring that the sum of parts always equals the total. Accuracy is non-negotiable for financial transactions.

### III. Seamless User Experience
The interface MUST be intuitive, fast, and accessible. Users SHOULD be able to record and split an expense in under 30 seconds. Complexity MUST be justified and hidden from the primary user journeys.

### IV. Cross-Platform Consistency
User data MUST be synchronized accurately across all supported devices and platforms. Conflicts SHOULD be resolved automatically where possible, prioritizing the most recent user intent.

### V. Modular & Testable Architecture
The codebase MUST follow a modular design, with core logic decoupled from the UI and external services. Every feature MUST be backed by automated tests (unit, integration, or contract) as specified in the implementation plans.

## Technical Constraints
SplitMate will be built using a modern, type-safe stack.
- **Frontend**: React with TypeScript for a responsive and robust web interface.
- **Backend**: Node.js (Express or NestJS) with TypeScript.
- **Database**: PostgreSQL for relational data integrity, with Redis for caching if necessary.
- **API**: REST or GraphQL with strict schema validation.

## Operational Standards
- **CI/CD**: Every merge request MUST pass a suite of automated linting, type-checking, and testing gates.
- **Code Reviews**: All changes MUST be reviewed by at least one other maintainer, focusing on principle alignment and code quality.
- **Documentation**: All new features and architectural changes MUST be documented in the repository.

## Governance
This constitution supersedes all other project practices. Amendments require a formal proposal, consensus among lead maintainers, and a clear migration plan for any breaking changes. All PRs and reviews MUST verify compliance with these principles.

**Version**: 1.0.0 | **Ratified**: 2026-06-09 | **Last Amended**: 2026-06-09
