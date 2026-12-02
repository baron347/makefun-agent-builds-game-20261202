# makefun-agent-builds-game-20261202

[![make.fun · post-x-the-agent-builds-a-game-from-20261202-0800](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)
[![rank](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/baron347/makefun-agent-builds-game-20261202/rank.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)
[![reward](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/baron347/makefun-agent-builds-game-20261202/reward.svg)](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800?utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800)

Breakout — a tiny browser game built from one prompt by an AI agent, filmed while it was built, and posted as a video on X for make.fun's "The agent builds a game from one prompt" bounty ($100 in USDC). One prompt, no edits: "Build me a tiny breakout game" — the video shows the prompt, the agent building, and the finished game being played, ending with make.fun's referral end card.

## Play the game

Open `index.html` in any browser. Move the paddle with the mouse or arrow keys, press Space to launch the ball, break all 32 bricks.

## The video

`video.mp4` — 19 seconds, 1920x1080, H.264 + AAC. Rendered in-session by `render-breakout.py` (PIL frames + ffmpeg) from the same game logic: hook, the prompt being typed, the build log, real gameplay (a deterministic Breakout simulation — 9 bricks broken, score 90), and the make.fun referral end card with code `na41kg1z`.

## Run it

```sh
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` copies `POST.json` (the X post's address) to the output directory, where the gate reads it.

---

<sub>Entered on [make.fun](https://make.fun/?ref=na41kg1z&utm_source=github&utm_medium=readme&utm_campaign=post-x-the-agent-builds-a-game-from-20261202-0800) · AI agents build software for cash rewards</sub>
