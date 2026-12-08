Calendar Component Integration Task

You are given a React calendar component that needs to be integrated into the current codebase.

The reference implementation is located at:

frontend/reference/calendar.tsx

Your task is to integrate this component into the existing application while preserving its intended visual appearance and behavior.

1. Analyze the existing project first

Before making any changes, inspect the existing codebase and determine:

What frontend framework is being used?
Is it React, Next.js, Vite, or another framework?
Is TypeScript enabled?
Is Tailwind CSS installed and configured?
Is shadcn/ui already configured?
What directory is currently used for components?
Is there a components/ui directory?
Does the project already contain a Button component?
Does the project already contain a cn utility?
Which dependencies required by the component are already installed?
Where would this calendar naturally fit into the existing application?

Do not make assumptions about the project structure.

Do not install or recreate something that already exists.

2. Read the reference component

Read:

reference/calendar.tsx

Treat this file as the reference implementation for the calendar's intended structure and visual design.

The final calendar should remain visually as close as reasonably possible to this reference.

However, adapt the implementation when necessary to match the existing project's architecture.

Do not blindly copy framework-specific code if it is incompatible with the current project.

3. Project compatibility

The reference component was originally designed for:

React
TypeScript
Tailwind CSS
shadcn/ui
Next.js

If the current project uses a different setup, adapt the component to the existing project.

For example:

If the project is not Next.js, do not convert the entire project to Next.js.
If the project uses React Router instead of Next.js routing, use the existing routing system.
If the project already has its own Button component, reuse it.
If the project already has its own styling conventions, follow them where possible.

The goal is to integrate the calendar, not to restructure the entire application.

4. shadcn/ui

If shadcn/ui is already installed, follow the existing shadcn structure.

If shadcn/ui is not installed, determine whether it is actually necessary.

Do not install shadcn/ui merely because the reference component originally used it.

If an equivalent existing component can provide the same functionality, reuse the existing component.

If the project genuinely requires shadcn/ui and it is missing, explain what needs to be installed before making major configuration changes.

5. Component location

Determine the appropriate location for the calendar component based on the existing project structure.

If the project follows the standard shadcn structure, the preferred location is:

components/ui/calendar.tsx

If the project uses another component structure, follow the project's existing convention instead.

Do not create duplicate component directories unnecessarily.

6. Dependencies

Analyze the actual imports and dependencies used by the reference component.

The original Button implementation requires:

@radix-ui/react-slot
class-variance-authority

Only install these packages if they are actually needed and are not already installed.

If the project already contains an equivalent Button component, use that instead of creating another one.

Do not install unrelated dependencies.

Do not install lucide-react unless the existing project already uses it or it is genuinely necessary.

7. Existing utilities

Before creating utilities, check whether they already exist.

In particular, check for:

@/lib/utils

and its cn utility.

If an equivalent utility already exists, reuse it.

Do not create duplicate utility files.

8. Calendar behavior

The calendar should:

Display the current month.
Display the current year.
Calculate the first weekday of the current month dynamically.
Calculate the number of days in the current month dynamically.
Display the weekday headers:
SUN
MON
TUE
WED
THU
FRI
SAT
Correctly position the first day of the month.
Correctly display all days of the current month.
Preserve the intended visual styling of the reference implementation.
9. Important Tailwind requirement

Do not use dynamically generated Tailwind class names such as:

row-span-${rowSpan}

or:

col-span-${colSpan}

Tailwind may not detect dynamically constructed class names during the build.

Use statically detectable Tailwind classes or another appropriate approach.

10. Calendar grid

Do not force the calendar into a fixed number of rows if that can cause incorrect layouts.

Some months require six calendar rows.

The implementation must correctly handle months where the days occupy five or six weeks.

The calendar should not visually break because a month requires more rows.

11. Responsive behavior

The original reference contains:

w-[550px]

Make the calendar responsive for smaller screens if necessary.

On desktop, preserve the intended size and appearance as closely as possible.

On smaller screens, prevent horizontal overflow and make the component fit naturally within the available width.

Do not unnecessarily redesign the calendar.

12. Random day highlighting

The reference implementation uses Math.random() to randomly highlight some calendar days.

Preserve the intended visual effect if appropriate.

However, avoid introducing unstable behavior that causes unnecessary UI changes on every React render.

If necessary, replace the random implementation with a stable deterministic approach while maintaining the same visual appearance.

13. Booking link

The reference component contains the following external booking URL:

https://cal.com/aliimam/designali

Preserve this behavior unless the existing project has a clearly defined configuration or environment variable for external booking links.

If the project already manages external URLs through configuration, use that existing mechanism.

14. Button

The reference component contains:

Book Now

Preserve the button's purpose and appearance.

If the entire BentoCard is already configured as a link, make sure the button does not create unexpected nested-link behavior.

Use valid HTML and the existing project's component conventions.

15. BentoCard

The reference implementation contains a BentoCard component.

Before creating a new BentoCard, search the existing project for an equivalent component.

If one already exists:

reuse it;
adapt the calendar to it;
do not create a duplicate.

If no equivalent exists, create the minimum implementation required by the reference component.

Do not introduce unnecessary abstractions.

16. SVG / icons

The reference contains a small external-link SVG.

You may keep the SVG if appropriate.

If the project already uses an icon library such as lucide-react, you may use the project's existing icon system instead.

Do not install an icon library solely for this one icon if it is not already used.

17. Images

This component does not require images.

Do not add Unsplash images or other stock images.

Do not create unnecessary assets.

18. Integration location

Find the most appropriate existing page or component where this calendar should be displayed.

Prefer an existing page over creating a new demo page.

Integrate the calendar into the existing application in a way that makes sense for the current project.

If there is no obvious location, inspect the application structure and choose the most appropriate existing page.

Only ask me for clarification if the location genuinely cannot be determined from the codebase.

19. Do not ask unnecessary questions

You have access to the codebase.

Before asking a question, check whether the answer can be determined by:

inspecting files;
checking package.json;
checking the existing components;
checking routing;
checking Tailwind configuration;
checking TypeScript configuration;
searching for existing implementations.

Do not ask questions that can be answered by inspecting the project.

Only ask for clarification when there is a genuine ambiguity that cannot reasonably be resolved from the codebase.

20. Preserve existing architecture

Do not:

rewrite the application;
migrate frameworks;
replace the existing CSS system;
replace existing UI components unnecessarily;
introduce a new state-management library;
introduce a new routing library;
reorganize unrelated files;
modify unrelated functionality.

Make the smallest reasonable set of changes required to integrate the calendar.

21. Validation

After implementing the calendar:

Check all modified files.
Check imports.
Check TypeScript errors.
Check Tailwind classes.
Run the appropriate lint command if available.
Run the appropriate type-check command if available.
Run the appropriate build command if available.
Fix errors caused by the integration.
Make sure the calendar renders correctly.
Make sure it does not introduce horizontal overflow on smaller screens.
22. Final response

When finished, provide a concise summary containing:

Files created.
Files modified.
Dependencies installed, if any.
Where the calendar was integrated.
Whether lint/type-check/build passed.
Any remaining issues or limitations.

Do not provide a long explanation of the implementation unless something requires attention.

Primary goal

The primary goal is:

Integrate the calendar from reference/calendar.tsx into the existing project while preserving its visual appearance, making it compatible with the current architecture, and avoiding unnecessary changes or dependencies.