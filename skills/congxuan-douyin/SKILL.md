---
name: congxuan-douyin
description: 下载公开抖音短视频并提取发布文案、口播文案，或查询聪选 AI 积分。Use for public Douyin share links, video downloads, transcription, and Congxuan AI credit balance.
license: MIT
---

# 聪选 AI 抖音短视频下载与文案提取

Use `scripts/jiezhi.py` from this skill directory. The script requires Python 3.10+, HTTPS access to the Congxuan AI API, and a user-issued Skill authorization code. It outputs JSON.

## First use

1. Direct the user to [聪选 AI 授权码设置](https://icloverai.cn/app/skill-keys) to create a Skill authorization code.
2. Ask the user to run `python3 scripts/jiezhi.py login` themselves in an interactive terminal and enter the code at the hidden prompt. Use the full script path if they are in a different directory. On Windows, use `py -3` if needed. Managed clients can inject `CONGXUAN_SKILL_CODE` from their credential settings.
3. Keep the code out of chat messages, command arguments, logs, and source files. Run `python3 scripts/jiezhi.py balance` to verify access. Only use the loopback API override for local testing.

## Commands

- `python3 scripts/jiezhi.py balance` checks the spendable balance for free.
- `python3 scripts/jiezhi.py submit "<抖音分享链接或完整分享文案>"` creates a task costing 1 credit. Submit only after the user requests the extraction. If the user supplies only a creator account, request a public work's share link.
- `python3 scripts/jiezhi.py status "<task_id>"` checks a submitted task at no charge. Use `wait "<task_id>"` to wait for the result, or return the task ID if the client's tool timeout is shorter than the job.

After submission, keep the task ID and query that task. Do not create a second paid task just because it is still running or the connection dropped. If submission timed out and a request key was reported, reuse it with `submit --request-key "<key>" "<原始分享链接>"`.

When the status is `done`, return `title` as the original published copy, `transcript` as the spoken transcript, and `source_url` plus the temporary `video_url` when available. The video is retained for two hours and a fresh download link can be fetched with `status`. A failed job is refunded automatically. If the balance is insufficient, direct the user to [聪选 AI 积分](https://icloverai.cn/app/credits).
