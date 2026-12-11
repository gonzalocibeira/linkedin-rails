---
name: li-rails-help
description: Explain the LinkedIn Rails editorial system and its skills, show the fixed workflow map, and give Codex or Claude Code invocation examples. Works without a profile or workspace.
---

# Help with LinkedIn Rails

Introduce LinkedIn Rails as an agent-assisted editorial system for LinkedIn. Explain how thirteen skills guide the host agent, a portable knowledge workspace preserves context and decisions, and a local Python helper validates state and applies approved file changes. Connect planning, drafting, assets, review and scheduling with research and analytics that inform future work. Describe the skills as the system's workflow entry points. It runs inside Codex or Claude Code using the host's available tools and explicit human approvals.

Read [the skill catalog](references/catalog.md). Always show a fixed workflow map as an image: [English](assets/rails-map.png) or [Spanish](assets/rails-map-es.png). Use the Spanish image when the user requests Spanish or is speaking Spanish; use English otherwise. An explicit language request takes precedence over conversation language. Show both when requested. Keep the actual skill/command names unchanged in either language.

Use the host's local-image display mechanism or a Markdown image with the asset's resolved absolute installed path. Use the same bundled image for each language every time; do not regenerate or personalize it. If the host cannot display local media, attach or link that same image and explain the display limitation. Explain the catalog and examples in the chosen language.

Explain all thirteen skills in a compact table. Include the three approval scopes: saving working material, approving final publication material, and authorizing exact browser scheduling. Editorial approval never grants scheduling permission.

Show both invocation styles, adjusting examples to the user's next step:

```text
Codex: $li-rails-start
Claude Code: /li-rails-start
```

Explain the usual route: start → schedule/ideas → draft → optional asset → review → post-schedule. Research, update and analyze feed the knowledge file; status reads it. The full suite must be installed together, and rendering/browser workflows need suitable host tools.

Do not require onboarding, create files, inspect private inputs, or alter workspace state just to provide help.
