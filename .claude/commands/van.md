---
description: "Memory Bank: инициализация, определение сложности задачи (Level 1-4), маршрутизация"
argument-hint: "<описание задачи>"
---

# VAN Command - Initialization & Entry Point

This command initializes the Memory Bank system, performs platform detection, determines task complexity, and routes to appropriate workflows.

## Memory Bank Integration

**CRITICAL:** All Memory Bank files are located in `memory-bank/` directory:
- `memory-bank/tasks.md` - Source of truth for task tracking
- `memory-bank/activeContext.md` - Current focus
- `memory-bank/progress.md` - Implementation status
- `memory-bank/projectbrief.md` - Project foundation

## Rules

Перед началом прочитай `.claude/memory-bank-rules.md` (пути от корня проекта). 

Задача от пользователя: $ARGUMENTS

## Workflow

1. **Platform Detection**
   - Detect operating system
   - Adapt commands for platform
   - Set path separators

2. **Memory Bank Verification**
   - Check if `memory-bank/` directory exists
   - If not, create Memory Bank structure
   - Verify essential files exist

3. **Task Analysis**
   - Read `memory-bank/tasks.md` if exists
   - Analyze task requirements
   - Determine complexity level (1-4)

4. **Route Based on Complexity**
   - **Level 1:** Continue in VAN mode, proceed to implementation
   - **Level 2-4:** Transition to `/plan` command

5. **Update Memory Bank**
   - Update `memory-bank/tasks.md` with complexity determination
   - Update `memory-bank/activeContext.md` with current focus

## Usage

Type `/van` followed by your task description or initialization request.

Example:
```
/van Initialize project for adding user authentication feature
```

## Next Steps

- **Level 1 tasks:** Proceed directly to `/build` command
- **Level 2-4 tasks:** Use `/plan` command for detailed planning

