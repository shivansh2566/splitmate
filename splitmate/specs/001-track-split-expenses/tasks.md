# Tasks: Track and Split Shared Expenses

**Input**: Design documents from `specs/001-track-split-expenses/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Test tasks are included to ensure reliability and accuracy of the core splitting logic, as per Constitution Principle II.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Initialize Python 3.11+ virtual environment
- [x] T002 Create project structure (app/, tests/, requirements.txt) per implementation plan
- [x] T003 [P] Configure ruff and black for linting and formatting

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

- [x] T004 Setup Flask application with SQLAlchemy (SQLite) and Flask-Migrate configuration in app/__init__.py
- [x] T005 Implement base SQLAlchemy models (User, Group, GroupMember) in app/models/core.py
- [x] T006 Setup core splitting logic library structure in app/lib/splitting.py
- [x] T007 [P] Configure logging and global error handling in app/errors.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create and Manage Groups (Priority: P1) 🎯 MVP

**Goal**: Enable users to create groups and invite friends via an acceptance-based flow.

**Independent Test**: Create a group, send an invitation, and verify the recipient only appears in the member list after accepting the token.

### Implementation for User Story 1

- [x] T008 [P] [US1] Create Invitation model with token and status in app/models/invitation.py
- [x] T009 [US1] Implement GroupService (create_group, get_details) in app/services/group_service.py
- [x] T010 [US1] Implement InvitationService (create_invitation, accept_invitation) in app/services/invitation_service.py
- [x] T011 [US1] Create API endpoints for groups and invitations in app/api/groups.py
- [x] T012 [US1] Create basic Jinja2 templates for group creation and invitation handling in app/templates/groups/

**Checkpoint**: User Story 1 complete - groups and invitations are functional.

---

## Phase 4: User Story 2 - Log and Track Expenses (Priority: P1)

**Goal**: Allow group members to log expenses with penny-perfect accuracy.

**Independent Test**: Log multiple expenses in a group and verify the history correctly reflects the payer and amount (cents).

### Implementation for User Story 2

- [x] T013 [P] [US2] Create Expense model with amount_cents and payer_id in app/models/expense.py
- [x] T014 [US2] Implement ExpenseService (log_expense, get_history) in app/services/expense_service.py
- [x] T015 [US2] Implement integer-based (cents) amount validation in app/lib/splitting.py
- [x] T016 [US2] Create API endpoints for expense logging in app/api/expenses.py
- [x] T017 [US2] Create UI for logging expenses in app/templates/expenses/

**Checkpoint**: User Story 2 complete - expenses can be logged and tracked.

---

## Phase 5: User Story 3 - Automatic Debt Calculation & Settlement (Priority: P1)

**Goal**: Automatically calculate balances and suggest intuitive settlement transactions.

**Independent Test**: Use Scenario 2 and 3 from quickstart.md to verify that total net balances sum to zero and suggested transfers are intuitive.

### Implementation for User Story 3

- [x] T018 [US3] Implement net balance calculation logic (Total Paid - Total Share) in app/lib/splitting.py
- [x] T019 [US3] Implement intuitive settlement algorithm (Greedy matching) in app/lib/splitting.py
- [x] T020 [US3] Create API endpoints for /balances and /settlements in app/api/settlements.py
- [x] T021 [US3] Create UI for viewing balances and suggested settlements in app/templates/settlements/

**Checkpoint**: All core user stories complete - SplitMate is fully functional.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T022 [P] Implement input validation using Pydantic in app/api/schemas.py
- [x] T023 [P] Add unit tests for core splitting logic in tests/unit/test_splitting.py
- [x] T024 [P] Update README.md with final quickstart instructions and usage guide
- [x] T025 Final UI/UX refinements and CSS styling in app/static/css/main.css

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies.
- **Foundational (Phase 2)**: Depends on Phase 1 completion.
- **User Stories (Phase 3+)**: All depend on Phase 2 completion.
  - US1 (Phase 3) is a prerequisite for US2 and US3 because it manages group membership.
  - US2 (Phase 4) is a prerequisite for US3 as it provides the expense data needed for settlements.
- **Polish (Phase 6)**: Depends on all user stories being complete.

---

## Implementation Strategy

### MVP First (User Story 1 & 2)

1. Complete Setup and Foundation.
2. Complete US1 (Groups & Invitations) and US2 (Expense Logging).
3. **STOP and VALIDATE**: Test basic group expense tracking.

### Incremental Delivery

1. Foundation → Infrastructure ready.
2. Add US1 → Privacy-first group management ready.
3. Add US2 → Expense tracking ready.
4. Add US3 → Full settlement logic ready.
5. Polish → Production-ready feature.

---

## Parallel Opportunities

- T003 (Linting) can run in parallel with T001/T002.
- T007 (Logging) can run in parallel with T004/T005/T006.
- T008 (Invitation Model) can run in parallel with T009 (Group Service).
- T022, T023, T024 can run in parallel during the Polish phase.
