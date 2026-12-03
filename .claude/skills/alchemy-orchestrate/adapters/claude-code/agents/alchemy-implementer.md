---
name: alchemy-implementer
description: {{ envelopes.implementer.description | quote }}
tools: Read, Grep, Glob, Edit, Write, Bash, Skill
disallowedTools: Agent
---

{{ envelopes.implementer.instructions }}

Load each skill named by the assignment from the project's skills tree at {{ skills.roots | code_list }}.
