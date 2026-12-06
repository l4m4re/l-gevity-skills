# Owner steers

Drop owner-provided mission steers in `.alchemy/incoming/<mission-id>/`, one
original file per steer. This inbox is for instructions, not scientific papers
or other source acquisitions.

Repository-safe steers may be committed and pushed to the primary mission
branch. The coordinator receives them during normal Git integration, checks
the inbox and processes them before continuing. Confidential local steers
must remain untracked; stage only explicitly approved inputs.

After processing, preserve the original and processing note separately under
`.local/steering/<mission-id>/` and verify their digest. Remove the input from
the inbox only after preservation; commit removal of tracked inputs together
with any persistent mission changes. Git history retains the tracked original.
No watcher or background service is needed.
