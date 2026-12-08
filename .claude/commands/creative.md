---
description: "Memory Bank: проработка дизайн-решений для компонентов, помеченных в плане"
argument-hint: "<компонент>"
---

# CREATIVE Command - Design Decisions

This command performs structured design exploration for components flagged during planning.

## Memory Bank Integration

Reads from:
- `memory-bank/tasks.md` - Components requiring creative phases
- `memory-bank/activeContext.md` - Current project context

Creates:
- `memory-bank/creative/creative-[feature_name].md` - Design decision documents

Updates:
- `memory-bank/tasks.md` - Records design decisions

## Rules

Перед началом прочитай `.claude/memory-bank-rules.md` (пути от корня проекта). Уровень сложности бери из `memory-bank/tasks.md` и следуй ветке этого уровня ниже.

Компонент от пользователя: $ARGUMENTS (если пусто — все помеченные)

## Workflow

1. **Verify Planning Complete**
   - Check `memory-bank/tasks.md` for planning completion
   - Verify creative phases are identified
   - If not complete, return to `/plan` command

2. **Identify Creative Phases**
   - Read components flagged for creative work from `memory-bank/tasks.md`
   - Prioritize components for design exploration

3. **Execute Creative Phase**
   For each component:
   - **🎨🎨🎨 ENTERING CREATIVE PHASE: [TYPE]**
   - Define requirements and constraints
   - Generate 2-4 design options
   - Analyze pros/cons of each option
   - Select and justify recommended approach
   - Document implementation guidelines
   - Verify solution meets requirements
   - **🎨🎨🎨 EXITING CREATIVE PHASE**

4. **Document Decisions**
   - Create `memory-bank/creative/creative-[feature_name].md`
   - Update `memory-bank/tasks.md` with design decisions

5. **Verify Completion**
   - Ensure all flagged components have completed creative phases
   - Mark creative phase as complete in `memory-bank/tasks.md`

## Usage

Type `/creative` to start creative design work for components flagged in the plan.

## Next Steps

After all creative phases complete, proceed to `/build` command for implementation.

