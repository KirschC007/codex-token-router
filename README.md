# Token Router for Codex

[Deutsch: Installation und Beispiele](START-HIER.md) · [Download v2.0.0](https://github.com/KirschC007/codex-token-router/releases/download/v2.0.0/token-router-2.0.0.zip) · [MIT license](LICENSE)

A free, community-built Codex skill for choosing a model and reasoning effort **before** a substantial task. It recommends a switch only when there is a reason to interrupt you. You stay in control.

> **Example:** You ask for a complete application while using a setting intended for a smaller feature. The skill first clarifies the scope if needed. If a better fit is available, it suggests that setting and waits. Switch manually and reply **go**, or reply **trotzdem** (“continue as is”) to keep your current selection.

## How it decides

| Situation | What to expect |
| --- | --- |
| A quick question or continuation | No automatic reminder. |
| A new task estimated at 10+ minutes, or heavy token use | One preflight check before implementation. |
| A suitable current setting, missing metadata or unavailable target | No switch request. |
| A potential downgrade | Only for a bounded task with evidence of comparable quality **and** lower usage on your plan. |

Codex interprets the task and estimates the workload. A local Python script compares the selected tier with available settings. The ten-minute threshold is a forecast, not a timer. The skill is conversational guidance, not a background service, a hard gate, or an automatic switcher.

## Install

Requires a Codex client with skills and Python 3.9+ with SQLite support. The helper uses only the standard library. The skill and its example prompts are written in German; this guide explains the workflow in English.

1. Download and unpack the [release ZIP](https://github.com/KirschC007/codex-token-router/releases/download/v2.0.0/token-router-2.0.0.zip).
2. Copy the **token-router** folder into `~/.agents/skills/` so that `~/.agents/skills/token-router/SKILL.md` exists. If already installed, back up your previous copy outside the skills directory first. Keep only one active version.
3. In a new Codex chat, try: **“Use $token-router. Which model and effort would you recommend for a complete application? Explain in English. Advice only.”** Reopen Codex if the skill is missing.

### Optional: check substantial tasks by default

Append the following to your own `~/.codex/AGENTS.md` or to the project’s `AGENTS.md`. Keep your existing instructions. If you use a custom Codex home, use its instructions file.

```markdown
For new or materially changed tasks, clarify scope if it affects the choice.
Before implementation, use $token-router once for work estimated at 10+ minutes
or high token use. Prioritize quality. Only when action=pause is justified,
show the recommendation in the user's language and wait. Resume after “go”
following a manual switch or “continue as is” to keep the current settings.
Skip repeat reminders, respect explicit choices, and never change settings,
start another chat, or bypass approvals or tests for routing.
```

To uninstall, remove the skill folder from the search path and remove only the block you added.

## Verify locally

From the repository or extracted ZIP root (on Windows, use `py -3` if needed):

```sh
python3 -I -B token-router/scripts/test_route.py -v
python3 -I -B token-router/scripts/route.py --tier advanced --minutes 20 --current-model gpt-6.2-sol --current-effort high
```

The tests use a synthetic model catalog. The second command simulates the current selection but checks your local model catalog. It returns JSON. An absent catalog produces `catalog_unknown` and no interruption. Only `action=pause` calls for a prompt; a different target alone is not enough.

## Privacy and limitations

- No extra account, API key, telemetry, network calls or logs from the helper. Normal Codex account terms and usage still apply.
- The script checks `models_cache.json` in the Codex home directory. Unless a current model is supplied, it can read the current thread’s model and reasoning effort from `state_5.sqlite` in read-only mode. It does not query messages. These are internal formats and can change.
- [Routing policy](token-router/SKILL.md) and [implementation](token-router/scripts/route.py) are inspectable. Model mappings are heuristics, not measured savings or guarantees. The script does not read your bill or automatically establish equal quality.
- Independent project, not affiliated with OpenAI. See the [Codex skills guide](https://learn.chatgpt.com/docs/build-skills) and [model selection guide](https://learn.chatgpt.com/docs/model-selection).

## Contribute

Issues and pull requests are welcome. For a routing example, share a **synthetic** task, expected recommendation, actual result and version. Do not upload chat logs, account data, databases, tokens or customer code. Please add a regression test when changing a decision rule.
