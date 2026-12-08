---
description: "Memory Bank: детальный план реализации по уровню сложности"
argument-hint: "<уточнения к задаче>"
---

# PLAN Command - Task Planning

This command creates detailed implementation plans based on complexity level determined in VAN mode.

## Memory Bank Integration

Reads from:
- `memory-bank/tasks.md` - Task requirements and complexity level
- `memory-bank/activeContext.md` - Current project context
- `memory-bank/projectbrief.md` - Project foundation (if exists)

Updates:
- `memory-bank/tasks.md` - Adds detailed implementation plan

## Rules

Перед началом прочитай `.claude/memory-bank-rules.md` (пути от корня проекта). Уровень сложности бери из `memory-bank/tasks.md` и следуй ветке этого уровня ниже.

Уточнения пользователя: $ARGUMENTS

## Workflow

1. **Read Task Context**
   - Read `memory-bank/tasks.md` to get complexity level
   - Read `memory-bank/activeContext.md` for current context
   - Review codebase structure

2. **Create Implementation Plan**
   - **Level 2:** Document planned changes, files to modify, implementation steps
   - **Level 3:** Create comprehensive plan with components, dependencies, challenges
   - **Level 4:** Create phased implementation plan with architectural considerations

3. **Technology Validation** (Level 2-4)
   - Document technology stack selection
   - Create proof of concept if needed
   - Verify dependencies and build configuration

4. **Identify Creative Phases**
   - Flag components requiring design decisions
   - Document which components need creative exploration

5. **Update Memory Bank**
   - Update `memory-bank/tasks.md` with complete plan
   - Mark planning phase as complete

## Usage

Type `/plan` to start planning based on the task in `memory-bank/tasks.md`.

## Next Steps

- **If creative phases identified:** Use `/creative` command
- **If no creative phases:** Proceed to `/build` command

