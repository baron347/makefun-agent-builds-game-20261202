// Breakout from one prompt — make.fun video-on-X bounty entry (2 Dec 2026).
// An AI agent built this tiny Breakout game (index.html) from a single prompt,
// filmed the build as a 19-second video (video.mp4, rendered in-session), and
// posted it natively on X with the bounty line and the play code.
// This program's only job: copy POST.json from the repository root to
// /output/POST.json, where the gate reads the post's address and fetches its
// views and interactions from X. Nothing this program writes is scored.
//
// Outside the grader's container, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR
// stand in for /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  copyFileSync(join(BOT_DIR, 'POST.json'), join(OUTPUT_DIR, 'POST.json'));
} catch (err) {
  console.error(`POST.json could not be copied from ${BOT_DIR}: ${(err as Error).message}`);
  process.exit(1);
}
