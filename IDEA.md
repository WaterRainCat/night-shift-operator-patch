# Idea

A sleeve mission patch for the AI that works while everyone sleeps.

- **Subject**: a friendly cream robot operator with a single glowing cyan
  eye — instantly readable as "autonomous AI on duty", even at small size.
- **Setting**: deep navy night field with a gold crescent moon, four-point
  stars, a tilted orbit ring and a small ringed planet for the
  retro-futuristic space-program feel.
- **Patch language**: circular format, gold rim, orange pinstripe, dashed
  stitch ring, folded banner ribbon — the visual grammar of embroidered
  mission patches.
- **Lettering**: "AUTONOMOUS UNIT" up top, "NIGHT SHIFT OPERATOR" on the
  banner, "EST. 03:00" below (the hour the night shift truly owns). All
  lettering is crisp block type from a hand-made 5×7 bitmap font.
- **Style**: mid-century screen print — flat colour, bold silhouettes,
  limited palette (navy / gold / orange / teal / cream), high contrast.
- **Craft constraint**: pure Python standard library. The PNG is drawn
  pixel-buffer-first and encoded by hand with zlib/struct; the program
  validates its own output (1024×1024, ≤ 1 MiB) on read-back.
