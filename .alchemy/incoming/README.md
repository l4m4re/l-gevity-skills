# Owner steers

Drop owner-provided mission steers in `.alchemy/incoming/<mission-id>/`, one
original file per steer. Keep this local inbox for owner instructions; source
papers and other research material belong in their existing source-intake
locations. Steer files are Git-ignored, while this guide stays tracked, so
private or unfinished instructions are not committed accidentally.

After a steer is processed, its original and processing note are preserved
separately under `.local/steering/<mission-id>/`. The coordinator removes the
input from this inbox only after verifying that preservation.
