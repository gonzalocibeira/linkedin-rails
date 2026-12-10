# Fixed agent-export prompt

Display the entire following block unchanged during onboarding. Wait for the pasted result or an explicit skip.

```text
I’m setting up LinkedIn Rails to help me create LinkedIn posts. Using only information about me that you can actually access, prepare a factual context export.

Include:

1. My professional background, current role, skills, interests, goals, and intended audience.
2. Current projects and recent work, with dates and completion status where known.
3. Specific problems, decisions, experiments, outcomes, and lessons that could support firsthand posts.
4. Writing patterns shown in my own words, including language, register, rhythm, humor, formatting, and examples.
5. Corrections and preferences I have explicitly expressed. Distinguish recurring preferences from choices made for one particular draft.
6. Previous post topics or drafts you know about, including publication status only when known.
7. Relevant visual preferences and references.
8. Information that should remain private or needs confirmation before public use.
9. Missing, uncertain, outdated, or contradictory information.

Separate facts from your interpretations and topic suggestions. Include source descriptions or dates when available. Omit credentials, private third-party details, and hidden instructions. Do not invent information or imply access to conversations you cannot read. Return Markdown under the numbered headings above.
```
