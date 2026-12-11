# Skill catalog

LinkedIn Rails is an agent-assisted editorial system for LinkedIn. Its thirteen skills are workflow entry points backed by a portable knowledge workspace and a local Python helper. Shared context, separate approval scopes and research/analytics feedback connect the tasks across sessions. Explain these roles before listing individual skills, using the user's language.

| Skill | Purpose | Example request |
| --- | --- | --- |
| `li-rails-start` | Build the approved profile/knowledge file from exports and context | Set up Rails from my CV. |
| `li-rails-help` | Explain all skills and show the fixed map | Show me how Rails works. |
| `li-rails-set-schedule` | Define weekly slots, content mix, timezone and exceptions | Three posts weekly; keep Friday lighter. |
| `li-rails-ideas` | Build a supported topic backlog | Suggest five ideas for product engineers. |
| `li-rails-draft` | Write or revise one post | Draft idea-… and keep the closing line. |
| `li-rails-draft-schedule` | Write complete drafts across the saved cadence | Draft four weeks starting next Monday. |
| `li-rails-asset` | Produce actual still/GIF/PDF assets | Make a five-page carousel for post-…. |
| `li-rails-review` | Preflight and collect save/editorial approval | Review these three posts and their assets. |
| `li-rails-research` | Find current sources, practices and relevant topics | Research this pillar and show the evidence. |
| `li-rails-update` | Add/correct context, facts, preferences or sharing decisions | Add what I learned from this prototype. |
| `li-rails-analyze` | Analyze exports and propose improvements/experiments | Compare these two monthly exports. |
| `li-rails-post-schedule` | Schedule exact approved material through a browser | Schedule these ready posts on my profile. |
| `li-rails-status` | Read the calendar, gaps, readiness and next actions | What is ready for next week? |

Codex uses `$li-rails-<name>`; Claude Code uses `/li-rails-<name>`. Parameters are natural language. All profile-dependent skills use `li-rails-<username>.md` plus its indexed files. Help works before onboarding. Profiles/CVs are required to start; analytics and agent exports require an explicit skip if unavailable. Browser/rendering work needs capable host tools.

Help has fixed English and Spanish images. Follow the requested language, otherwise the user's conversation language (Spanish or English); show both on request. Translate explanations while preserving invocable skill names.

Saving working material, approving final publication material, and authorizing exact browser scheduling are separate scopes. Every persistent change requires approval; temporary previews can be generated for review. Read-only status/help require no approval.
