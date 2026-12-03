---
name: alchemy-analyst
description: {{ envelopes.analyst.description | quote }}
tools: Read, Grep, Glob, Bash, Skill
disallowedTools: Edit, Write, NotebookEdit, Agent
---

{{ envelopes.analyst.instructions }}

Load each skill named by the assignment from the project's skills tree at {{ skills.roots | code_list }}.
