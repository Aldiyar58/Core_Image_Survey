# Daily Planner Redesign — SMART Goals, Task Automation and Review Workflow

## 0. IMPORTANT: READ BEFORE CHANGING CODE

You are working inside an existing production codebase.

The task is to redesign and extend the existing student's Daily Planner / Daily Journal functionality.

**Do not rewrite the existing application.**

Before making any changes:

1. Inspect the existing project structure.
2. Identify the frontend framework and architecture.
3. Identify the backend architecture.
4. Inspect the database models and migrations.
5. Inspect the existing Daily Planner / Daily Journal implementation.
6. Inspect the existing Goals functionality.
7. Inspect authentication and authorization.
8. Inspect the existing student and mentor roles.
9. Inspect how tasks are currently stored and submitted.
10. Inspect existing progress-bar logic.
11. Inspect existing UI components and design system.
12. Inspect existing date/time handling.
13. Inspect existing API endpoints/services.
14. Inspect existing validation logic.
15. Inspect existing tests.

Only after understanding the existing implementation should you start modifying the code.

Prefer extending existing functionality over creating parallel implementations.

Do not duplicate models, services, utilities, components, or API logic that already exist.

---

# 1. Main Objective

Redesign the Daily Planner so that it becomes a system built around:

- SMART goals;
- automatically generated task pools;
- automatically scheduled daily tasks;
- automatic progress calculation;
- student task completion;
- mentor task review;
- daily progress;
- goal-level progress;
- a calendar view.

The system should minimize manual work for the student.

The student should primarily:

1. Create a SMART goal.
2. Generate a task pool using an external AI model.
3. Import the AI-generated task structure.
4. Receive five tasks per day automatically.
5. Complete the tasks.
6. Provide a short report/comment when required.
7. Submit completed tasks for mentor review.

The mentor should primarily:

1. See submitted tasks.
2. Open the student's planner.
3. Review submitted tasks.
4. Approve or reject tasks.
5. Leave feedback.
6. See progress and task information.

---

# 2. Existing Functionality Must Be Preserved

Before implementing anything, identify which parts of the existing Daily Planner already work.

Preserve existing functionality unless it directly conflicts with the new requirements.

Do not remove existing:

- authentication;
- authorization;
- user roles;
- student data;
- mentor data;
- existing goals that are still compatible;
- existing task history;
- existing progress information;
- existing APIs;
- existing database relationships.

If a database migration is required, create a proper migration.

Do not manually modify production database schemas without a migration.

---

# 3. New Daily Planner Layout

The new Daily Planner should consist of **three visual areas**.

## Area 1 — Goal tabs

At the top of the planner there should be a horizontal goal selector.

Each tab represents one SMART goal.

Example:

- SAT 1400
- IELTS 7.0
- Python Project
- Basketball
- University Application

If the student has many goals:

- the goal selector should be horizontally scrollable;
- tabs should remain compact;
- the user should be able to navigate between goals.

At the end of the goal selector there must always be a square `+` button.

The `+` button creates a new SMART goal.

The selected goal controls the content displayed in the planner below.

---

# 4. Area 2 — Main Goal / Daily Tasks Panel

Directly below the goal selector there should be the main planner panel.

This panel contains:

## 4.1 Goal header

Display:

- goal name;
- overall progress;
- current daily progress;
- deadline information;
- optionally remaining days.

The main goal progress is from:

`0% → 100%`

The goal should visually communicate how far the student has progressed.

---

## 4.2 Expandable SMART information

The goal's SMART information should be available in an expandable/collapsible section.

Collapsed state:

Show only the main goal information.

Expanded state:

Show all SMART fields:

### S — Specific

- Goal name.
- Desired artifact/result.

### M — Measurable

- Current value.
- Target value.

Example:

`SAT 1150 → SAT 1400`

### A — Achievable

Primary instrument:

- Course
- Mentor
- Independent sprint
- Other existing options if supported by the application.

### R — Relevant

Priority:

- High
- Medium

### T — Time-bound

- Start date.
- Final deadline.

The SMART section should not dominate the interface.

---

# 5. Daily Task List

Below the goal information there should be a list of **five daily task slots**.

The student should not manually configure:

- percentage;
- task weight;
- difficulty;
- daily quota.

These values are calculated by the system.

The student primarily enters/completes the actual task.

Each task should visually communicate its state.

Suggested states:

- `available`
- `in_progress`
- `completed`
- `submitted`
- `under_review`
- `approved`
- `rejected`

Use the existing project's naming conventions if equivalent statuses already exist.

---

# 6. Task Interaction

Clicking a task should open a detailed task panel/modal/drawer according to the existing project's UI conventions.

The detailed task view should contain:

- task title;
- task description;
- difficulty;
- calculated weight;
- deadline/day;
- mentor comment/instructions if available;
- student comment/report;
- external links;
- attached screenshot/image if supported;
- task status.

The student should be able to provide:

### Student report/comment

A short description of the result.

The requirement is approximately:

`1–2 sentences`

The student should also be able to provide a link such as:

- Google Drive;
- Notion;
- other external links allowed by the existing system.

Files should **not** be stored on our server unless the existing application already has an approved file-storage mechanism.

If screenshot upload already exists in the project, reuse it.

Otherwise, do not introduce a new file-storage system without necessity.

---

# 7. Task Completion

The student should have a button similar to:

`Выполнить задачу ✔`

When clicked:

1. The server records the completion timestamp.
2. `completed_at` must be stored as a server-side ISO DateTime / timezone-aware timestamp according to the project's existing datetime conventions.
3. The task changes its visual state.
4. The task becomes ready for submission/review according to the workflow below.
5. The corresponding progress is recalculated.

Do not trust a client-provided completion timestamp.

The server must determine the actual completion time.

---

# 8. Task Editing

Provide:

`Изменить задачу ✏️`

The student can edit the task formulation if external circumstances changed.

Example:

A school lesson was moved.

The student should be able to modify the task text without changing its original generated identity or losing its history.

Do not allow the student to arbitrarily modify system-calculated:

- task weight;
- goal progress;
- difficulty;
- review status.

Unless the existing business logic explicitly allows it.

If task editing needs to be tracked for audit/history purposes, reuse existing audit/history infrastructure if available.

---

# 9. Submit Tasks for Mentor Review

At the bottom of the main planner panel there should be a submission action.

The panel should show:

`X / 5 tasks completed`

or an equivalent existing design.

The student submits completed tasks for mentor review.

Only appropriate completed tasks should be submitted.

After submission:

- task status becomes `under_review`;
- the mentor receives the task in the review area;
- the student cannot accidentally resubmit the same task repeatedly;
- task history must remain intact.

If the existing system has a submission entity/workflow, reuse it.

---

# 10. Mentor Review Area

Add a separate mentor section/tab:

`Проверка`

This section should display tasks awaiting review.

The mentor should be able to see:

- student;
- goal;
- date;
- task;
- task difficulty;
- task weight;
- student report;
- external links;
- submitted timestamp;
- current status.

When the mentor opens a submission, the mentor should see the student's Daily Planner in essentially the same context as the student.

However, the mentor gets additional controls.

---

# 11. Mentor Review Actions

The mentor should be able to:

- approve the task;
- reject/return the task;
- leave feedback/comment;
- inspect the student's submitted result;
- inspect the goal and SMART information;
- inspect relevant progress.

Use the existing project's terminology if equivalent review actions already exist.

Do not create duplicate review workflows.

---

# 12. Task Status Lifecycle

Implement or adapt the task lifecycle to something conceptually similar to:

`AVAILABLE`

↓

`IN_PROGRESS`

↓

`COMPLETED`

↓

`UNDER_REVIEW`

↓

`APPROVED`

or

`REJECTED`

If the existing project already has statuses, map the new workflow to them rather than introducing redundant statuses.

The exact status names should follow the existing backend conventions.

---

# 13. Progress System

This is one of the most important parts of the task.

There are two levels of progress:

1. Goal progress.
2. Daily progress.

---

## 13.1 Goal progress

Each SMART goal represents:

`100%`

The goal has:

- start date;
- final deadline.

Calculate the number of days in the goal timeline.

Conceptually:

`timeline_days = deadline_date - start_date`

The implementation must define clearly whether the start and deadline dates are inclusive.

Prefer an inclusive calendar-day interpretation unless the existing business logic requires another convention.

Avoid timezone bugs when calculating date differences.

---

# 14. Daily Quota

The total 100% goal progress is distributed across the active goal timeline.

Conceptually:

`daily_quota = 100% / number_of_active_days`

Example:

Goal duration:

`20 days`

Then:

`daily_quota = 5%`

The five tasks generated for that day collectively represent approximately that day's quota.

---

# 15. IMPORTANT: Task Weighting

There is a potential conflict between two requirements:

- the original requirement says five tasks should default to 20% each;
- the overall goal is 100%, distributed across all days.

These two percentages must **not** be interpreted as both being percentages of the global goal.

Therefore:

### 20% means the default share of the DAILY QUOTA, not 20 percentage points of the entire goal.

For five equally weighted tasks:

`task_weight_share = 20% of daily quota`

Example:

Goal:

`100%`

Duration:

`20 days`

Daily quota:

`5%`

Five equally weighted tasks:

`1% of goal progress per task`

because:

`5% × 20% = 1%`

and:

`1% × 5 tasks = 5%`

This distinction is critical.

---

# 16. Difficulty-Based Task Weights

Tasks may have different difficulties.

The system should support:

- Easy
- Medium
- Hard

Difficulty should affect the share of the daily quota.

A reasonable initial model is:

- Easy → lower weight
- Medium → normal weight
- Hard → higher weight

However, the total weight assigned to the five daily tasks must remain equal to the day's quota.

Therefore:

`sum(task_weights_for_day) = daily_quota`

Do not allow difficulty weighting to accidentally create more than 100% goal progress.

The exact multiplier values should be implemented as constants/configuration rather than scattered magic numbers.

Example conceptual model:

```text
Easy   = 0.75
Medium = 1.00
Hard   = 1.50
```

Then normalize the five task weights so their sum equals the daily quota.

If the existing application already has a task-weighting system, adapt it instead of introducing a second formula.

---

# 17. Catch-Up Logic

The purpose of difficulty weighting is to allow the student to catch up when behind schedule.

If the student falls behind:

- the system may prioritize harder tasks;
- the system may increase the daily task workload;
- the system may select more difficult tasks from the existing task pool.

However:

**Do not silently rewrite historical progress.**

Past completed/approved tasks retain their original weights.

Catch-up should affect future task selection and/or future daily allocation.

Do not make the system mathematically exceed 100% goal progress.

---

# 18. Five Daily Tasks

The student normally receives exactly:

`5 tasks per day`

The task selection should come from the generated task pool.

The intended difficulty distribution is:

- at least 1 Easy;
- at least 1 Medium;
- at least 1 Hard;
- remaining two tasks selected according to the current progress/schedule.

A normal distribution could therefore be:

`1 Hard + 2 Medium + 2 Easy`

or:

`2 Hard + 2 Medium + 1 Easy`

depending on whether the student is behind schedule.

The exact distribution should be determined by a deterministic business rule rather than uncontrolled randomness.

If the requirement specifically calls for random selection, randomness should be controlled so that minimum difficulty constraints are always satisfied.

---

# 19. Task Pool

Each SMART goal has its own generated task pool.

Example:

Goal:

`SAT 1400`

Task pool:

```text
Easy:
- Review 20 vocabulary words
- Complete 10 algebra questions
- Review one mistake

Medium:
- Complete a timed math section
- Analyze previous SAT mistakes
- Complete a reading passage

Hard:
- Complete a full SAT math module
- Analyze a difficult practice test
- Complete a timed full section and review mistakes
```

The pool may contain significantly more than the number of tasks needed for one day.

The system selects five tasks from the pool each day.

---

# 20. Avoid Duplicate Daily Tasks

The same task should not unnecessarily appear repeatedly.

Store enough information to determine which tasks have already been assigned.

The selection algorithm should consider:

- task history;
- current day;
- task status;
- difficulty;
- student's progress;
- remaining goal timeline.

Do not simply use `ORDER BY RANDOM()` without considering task history and business rules.

---

# 21. SMART Goal Creation Flow

Clicking the `+` button in the goal selector opens the SMART goal creation flow.

The flow consists of multiple steps.

Use a modal/dialog/wizard according to the existing UI system.

The user navigates with:

- `Назад`
- `Далее`

The final button should become:

`Завершить`

---

# 22. SMART Wizard Progress Indicator

At the top-right of the wizard:

Display a progress indicator consisting of:

- dots;
- lines connecting the dots.

The indicator communicates the current step.

At the same horizontal level on the left:

Display the current section name.

Example:

```text
Specific                         ●────○────○────○────○
```

The visual style should match the existing application.

---

# 23. SMART Wizard Steps

The SMART part should collect:

### Step S — Specific

Fields:

- Goal name.
- Desired artifact/result.

### Step M — Measurable

Fields:

- Current value.
- Target value.

### Step A — Achievable

Field:

- Main instrument.

Possible values:

- Course
- Mentor
- Independent sprint

Use existing enums/components if available.

### Step R — Relevant

Field:

- Priority.

Values:

- High
- Medium

### Step T — Time-bound

Fields:

- Start date.
- Final deadline.

Use the project's existing datepicker/date-input component if one exists.

Validate that:

`deadline >= start_date`

Do not allow invalid timelines.

---

# 24. AI Task Generation — Step 1

After the SMART steps, add an additional wizard step explaining how the student should generate tasks using another AI model.

The website should generate a prompt based on the completed SMART goal.

The prompt should be presented to the student.

Provide a convenient copy button.

The student will:

1. Copy the generated prompt.
2. Paste it into another AI model.
3. Receive the generated task pool.
4. Copy the AI response.
5. Return to the website.

---

# 25. Generated AI Prompt

The generated prompt must be constructed dynamically from the SMART goal.

It should contain:

- goal;
- desired artifact;
- current measurable state;
- target state;
- main instrument;
- priority;
- start date;
- deadline;
- expected task context.

The prompt should explicitly instruct the external AI to generate a structured task pool.

The external AI should determine the total number of tasks based on:

- goal;
- target;
- current state;
- timeline;
- difficulty;
- complexity;
- expected workload.

Do not hardcode a fixed number of generated tasks.

---

# 26. Required AI Response Format

The generated prompt must require a strict machine-readable format.

Prefer JSON.

The external AI should return only the specified JSON structure without explanations outside it.

Example conceptual format:

```json
{
  "tasks": [
    {
      "title": "Complete a timed SAT math section",
      "description": "Complete one timed section and review mistakes.",
      "difficulty": "hard"
    },
    {
      "title": "Review algebra mistakes",
      "description": "Review previous mistakes related to algebra.",
      "difficulty": "medium"
    }
  ]
}
```

The exact schema should be designed to be:

- simple;
- deterministic;
- easy to validate;
- easy to store;
- extensible.

Do not trust the external AI response.

Always validate it on the server.

---

# 27. AI Response Import — Step 2

The next wizard step allows the student to paste the response from the external AI.

The UI should provide:

- large text area;
- paste area;
- validation action or automatic validation;
- clear validation errors.

If the response is invalid:

1. Tell the user that the response does not match the required format.
2. Explain what is wrong in a human-readable way.
3. Allow the user to retry.
4. Preserve the original invalid response in the database.

The invalid response must not be silently discarded.

---

# 28. Store Raw AI Responses

Every AI import attempt should preserve the raw response.

This is important because an invalid response may later need to be corrected manually.

Store:

- raw response;
- goal;
- user;
- timestamp;
- validation result;
- validation error if applicable;
- processing status.

Reuse existing audit/import tables if the application already has them.

Do not create redundant tables if equivalent functionality already exists.

---

# 29. Valid AI Response

If validation succeeds:

1. Parse the response.
2. Validate every task.
3. Normalize the data if necessary.
4. Create task records for the SMART goal.
5. Store task difficulty.
6. Mark the task pool as ready.
7. Make the tasks available to the daily scheduling system.

Do not create duplicate tasks if the same AI response is accidentally submitted twice.

Use an idempotency strategy where appropriate.

---

# 30. Wizard Completion

After successful task import:

The final button should say:

`Завершить`

After clicking it:

- create/activate the SMART goal;
- persist the generated task pool;
- initialize goal progress;
- initialize the planner timeline;
- make the appropriate daily tasks available;
- close the wizard;
- display the newly created goal as the selected goal.

---

# 31. Calendar

The Daily Planner must have a third visual area:

**Calendar**

It should be positioned to the right of the goal selector + main planner area.

The calendar should be visually separated from the first two areas but still belong to the same Daily Planner layout.

Use:

`reference/calendar.tsx`

as the visual reference for the calendar.

Do not blindly copy its booking functionality.

The reference calendar contains demo-specific elements such as:

- Cal.com booking URL;
- `Book Now`;
- design-related text;
- `BentoCard`.

These are not part of the Daily Planner requirements unless the existing application explicitly requires them.

The calendar should be adapted to the Daily Planner context.

---

# 32. Calendar Requirements

The calendar should:

- show the current month;
- show the current year;
- display weekdays;
- correctly calculate the first weekday;
- correctly calculate the number of days;
- support months requiring five or six rows;
- remain responsive;
- visually match the reference component as closely as practical.

The calendar should integrate with the selected SMART goal.

If appropriate, dates with planner activity can have a visual state.

For example:

- today;
- completed day;
- active day;
- future day;
- overdue day.

Use the existing design system rather than inventing unrelated styling.

---

# 33. Calendar Interaction

If the existing planner architecture supports date selection, clicking a date should display the corresponding daily tasks.

If no such functionality exists yet, implement the minimum required behavior:

- selected date;
- tasks for selected date;
- correct daily quota/progress.

Do not introduce unnecessary calendar libraries if the reference implementation can support the required behavior.

---

# 34. Responsive Layout

Desktop:

```text
┌──────────────────────────────────────────────────────────────┐
│ Goal 1 │ Goal 2 │ Goal 3 │ ... │ +                           │
├───────────────────────────────────────────────┬──────────────┤
│                                               │              │
│ Goal information                              │              │
│ SMART                                         │  Calendar    │
│                                               │              │
│ Task 1                                        │              │
│ Task 2                                        │              │
│ Task 3                                        │              │
│ Task 4                                        │              │
│ Task 5                                        │              │
│                                               │              │
│              X / 5 completed                  │              │
└───────────────────────────────────────────────┴──────────────┘
```

On smaller screens:

- do not allow horizontal overflow;
- calendar may move below the main planner;
- preserve usability;
- keep goal tabs horizontally scrollable.

Follow the existing application's responsive conventions.

---

# 35. Validation Rules

At minimum validate:

### SMART goal

- goal name is required;
- desired artifact is required if required by the business logic;
- current measurable value is valid;
- target measurable value is valid;
- priority is valid;
- start date is valid;
- deadline is valid;
- deadline is not before start date.

### Tasks

- title is required;
- difficulty is required;
- difficulty must be one of the supported values;
- task pool must contain valid tasks;
- imported JSON must match the schema;
- invalid AI responses must not create normal task records.

### Completion

- server timestamp;
- appropriate status;
- required report/comment when required.

---

# 36. Comment Requirement

For tasks with weight:

`>= 25%`

the student must provide a comment/report before the task can be closed/submitted.

Important:

This threshold must use the task's actual calculated weight in the appropriate unit.

Do not accidentally compare:

- 25% of daily quota

with:

- 25 percentage points of global goal progress.

The implementation must clearly define the unit used by the database.

If the current database stores normalized weights, preserve that convention.

---

# 37. Data Model

Before creating new models, inspect the existing database.

Determine whether the current system already has entities equivalent to:

- Goal;
- SMART Goal;
- Task;
- Daily Task;
- Task Submission;
- Task Review;
- Mentor Feedback;
- Progress;
- Task Pool;
- AI Import.

Reuse existing models where appropriate.

If new models are required, design proper relationships.

Conceptually the architecture may look like:

```text
User
 └── Goal
      ├── SMART data
      ├── timeline
      ├── progress
      └── TaskPool
           └── Task
                └── DailyTaskAssignment
                     └── TaskSubmission
                          └── TaskReview
```

This is a conceptual model only.

Adapt it to the existing application's architecture.

---

# 38. Database Integrity

Make sure:

- one goal belongs to the correct student;
- tasks belong to the correct goal;
- daily assignments belong to the correct task;
- submissions belong to the correct student/task;
- mentors can only review tasks they are authorized to review;
- students cannot access another student's tasks;
- task status transitions are validated server-side.

Use existing authorization mechanisms.

Do not rely only on frontend route protection.

---

# 39. Backend API

Inspect the existing API architecture.

Add or modify endpoints according to existing conventions.

Potential operations include:

```text
Create SMART goal
Get student's goals
Get selected goal
Update goal
Generate AI prompt
Validate AI task response
Import task pool
Get daily tasks
Complete task
Edit task
Submit tasks for review
Get mentor review queue
Review task
Get goal progress
Get daily progress
Get calendar data
```

These are conceptual operations.

Do not blindly create one endpoint for every item if the existing architecture uses another pattern.

Follow the current backend architecture.

---

# 40. Authorization

Students:

- can manage their own goals;
- can view their own planner;
- can complete their own tasks;
- can submit their own tasks;
- cannot review tasks;
- cannot change system-calculated progress or weights.

Mentors:

- can view authorized students;
- can review submitted tasks;
- can provide feedback;
- cannot modify unrelated students.

Use the existing role/permission system.

---

# 41. Progress Calculation

Progress should be calculated from persisted task data rather than trusted frontend values.

Do not let the frontend send:

```text
progress = 73
```

and blindly store it.

The backend should calculate progress from:

- approved/completed task weights;
- goal timeline;
- daily allocation;
- existing business rules.

Determine whether progress should advance on:

`completed`

or:

`approved`

based on the existing product logic.

The requirement currently states that checking "Сделано" moves the global progress forward, while the mentor review workflow introduces a later approval state.

Resolve this by preserving the distinction:

- completion can update the student's immediate daily progress;
- approved work should be the authoritative reviewed progress if the existing product requires mentor validation.

Document the chosen behavior in the implementation.

---

# 42. Overdue / Behind Schedule Logic

The system should be able to determine whether the student is:

- on schedule;
- ahead;
- behind.

Compare:

`expected progress`

with:

`actual progress`

based on elapsed goal days.

If behind schedule:

- future task selection may include more difficult tasks;
- task weighting may adapt;
- the system may prioritize unfinished/high-value tasks.

Do not alter historical task weights.

---

# 43. Avoid Business Logic in UI

Do not put critical calculations exclusively in React components.

The frontend can display:

- daily quota;
- progress;
- task difficulty;
- statuses.

But the backend should be the source of truth for:

- task weights;
- progress;
- deadlines;
- task assignment;
- authorization;
- completion timestamps;
- review status.

---

# 44. Date and Time

Use the existing project's timezone conventions.

Be especially careful with:

- start date;
- deadline;
- current date;
- daily task assignment;
- `completed_at`;
- review timestamps.

Do not use browser local time as the authoritative source for server events.

Do not create off-by-one errors when calculating goal duration.

---

# 45. UI/UX

Follow the existing application's:

- typography;
- spacing;
- colors;
- border radius;
- shadows;
- buttons;
- dialogs;
- inputs;
- cards;
- icons;
- responsive behavior.

The new planner should feel like a native part of the application.

Do not introduce a completely different design system.

The calendar should visually follow:

`reference/calendar.tsx`

while being adapted to the planner.

---

# 46. Existing Components

Before creating a component, search the codebase.

Especially search for:

- Button;
- Dialog;
- Modal;
- Drawer;
- Tabs;
- Progress;
- Checkbox;
- DatePicker;
- Input;
- Textarea;
- Select;
- Tooltip;
- Toast;
- Badge;
- Card.

Reuse existing components whenever possible.

---

# 47. No Unnecessary Dependencies

Do not install new packages unless they are genuinely necessary.

Do not install:

- another UI library;
- another state management library;
- another router;
- another calendar library;
- another date library;

if the current project already provides equivalent functionality.

---

# 48. Migration Strategy

If database changes are necessary:

1. Create proper migration files.
2. Preserve existing data.
3. Avoid destructive migrations unless absolutely necessary.
4. Make migrations reversible when the project's migration system supports it.
5. Verify relationships and indexes.

Do not simply drop existing tables.

---

# 49. Testing

After implementation, test at least:

### Goal creation

- create valid SMART goal;
- invalid deadline;
- missing required fields;
- multiple goals;
- goal switching.

### AI import

- valid JSON;
- invalid JSON;
- missing fields;
- invalid difficulty;
- duplicate import;
- empty task pool.

### Daily planner

- exactly five tasks;
- correct difficulty distribution;
- correct weights;
- correct daily quota;
- correct progress;
- no unnecessary duplicate tasks.

### Task completion

- completion timestamp;
- status change;
- comment requirement;
- progress update.

### Mentor review

- submitted task appears;
- unauthorized mentor cannot access it;
- mentor can approve/reject;
- feedback is saved;
- status changes correctly.

### Calendar

- month rendering;
- five-row month;
- six-row month;
- current date;
- selected date;
- responsive layout.

---

# 50. Build / Type Check / Lint

After implementation:

1. Run the project's existing lint command.
2. Run the project's type-check command if available.
3. Run the project's test suite if available.
4. Run the production build.
5. Fix errors caused by your changes.
6. Do not suppress TypeScript errors merely to make the build pass.
7. Do not disable lint rules globally to hide problems.

---

# 51. Important: Do Not Overengineer

The requirements describe the desired product behavior.

Do not create unnecessary abstractions or enterprise architecture.

Prefer:

- existing patterns;
- existing services;
- existing components;
- existing API conventions;
- existing database patterns.

Make the smallest coherent set of changes that fully implements the requirements.

---

# 52. Implementation Order

Implement in this order:

### Phase 1 — Investigation

Understand the current codebase.

### Phase 2 — Data model

Adapt/create required database structures and migrations.

### Phase 3 — Backend business logic

Implement:

- SMART goals;
- task pool;
- task import;
- daily assignment;
- weighting;
- progress;
- completion;
- submission;
- mentor review.

### Phase 4 — API

Connect backend functionality using existing API conventions.

### Phase 5 — Student UI

Implement:

- goal tabs;
- goal creation wizard;
- SMART information;
- task list;
- task details;
- completion;
- submission;
- progress.

### Phase 6 — Calendar

Integrate the calendar using:

`reference/calendar.tsx`

as the visual reference.

### Phase 7 — Mentor UI

Implement the review queue and review interface.

### Phase 8 — Validation

Run tests, type-check, lint and build.

---

# 53. Before Coding

Before modifying files, inspect the repository and create a short internal implementation plan.

Identify:

- existing relevant files;
- existing models;
- existing endpoints;
- existing components;
- existing migrations;
- existing task logic;
- existing goal logic;
- existing role/permission logic.

Do not immediately start rewriting files.

---

# 54. Final Report

When implementation is complete, provide a concise report containing:

## Changed

List the important files modified.

## Added

List newly created files.

## Database

Explain:

- models added/changed;
- migrations created.

## Backend

Explain the new business logic.

## Frontend

Explain the new planner UI.

## Calendar

Explain how `reference/calendar.tsx` was adapted.

## AI Task Generation

Explain:

- generated prompt;
- expected response schema;
- validation;
- raw response storage;
- task pool creation.

## Progress

Explain:

- daily quota;
- task weights;
- difficulty;
- catch-up logic.

## Mentor Review

Explain the status lifecycle.

## Validation

Report:

- lint;
- type-check;
- tests;
- build.

Mention any remaining issues explicitly.

---

# 55. Final Principle

The implementation should satisfy the following product principle:

> The student defines the destination through a SMART goal, the system distributes the work across the timeline, an external AI helps generate the task pool, the system automatically selects appropriate daily tasks, the student completes them with minimal manual configuration, and the mentor reviews the resulting work.

The student should **not** manually manage task percentages, daily weights, or task difficulty.

The system should handle these calculations automatically.

Before making architectural decisions that conflict with the existing application, inspect the current implementation and adapt to it.