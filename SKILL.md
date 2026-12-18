---
name: support-agent-openenv
description: Run, test and evaluate AI agents on SupportAgent OpenEnv, an OpenEnv-style customer-support simulation (password reset, refund eligibility, technical troubleshooting) with a FastAPI server, tool actions, dense rewards and deterministic 0.0-1.0 graders. Use when the user wants to start the environment, run a baseline LLM agent against it, verify it works, add tasks or graders, or debug scores.
---

# SupportAgent OpenEnv

A reinforcement-learning-style environment where an agent plays a customer support rep. It
talks to a knowledge base, user database and order database through five tool actions, and each
task ends with a deterministic grader returning a score from `0.0` to `1.0`.

Everything is served over HTTP by `server/app.py` (FastAPI, port 3000). All commands below run
from the directory containing this file.

## 1. Set up and start

Requires Python 3.10+.

```bash
pip install -r requirements.txt
uvicorn server.app:app --host 0.0.0.0 --port 3000
```

Run the server in the background or a second terminal. Confirm it is up:
`curl http://localhost:3000/` should return `{"message": "SupportAgent OpenEnv is running", ...}`.

Docker alternative: `docker build -t support-agent-env . && docker run -p 3000:3000 support-agent-env`.

## 2. Verify the install (no API key needed)

```bash
python validate_spec.py            # OpenEnv spec check: reset/step/state models
python scripts/smoke_test.py       # scripted run of all 3 tasks; expect 1.0 each
pip install -r requirements-dev.txt && pytest -q   # 11 tests
```

If `smoke_test.py` does not print `1.0` for every task, the server is not running on port 3000
or the code has been modified. Fix that before evaluating any agent.

## 3. Run an LLM agent

`inference.py` is a baseline agent using any OpenAI-compatible API.

```bash
export OPENAI_API_KEY=...        # or GEMINI_API_KEY (auto-uses Gemini's OpenAI-compatible endpoint)
export API_BASE_URL=http://localhost:3000   # where the ENVIRONMENT runs (not the LLM)
export MODEL_NAME=gpt-4o         # optional
export LLM_API_BASE=...          # optional custom LLM endpoint
export TASK_ID=task_medium       # optional: run a single task
python inference.py
```

It logs `[START]`, `[STEP]`, `[END]` lines per task and prints `Overall Baseline Score`.
Never hard-code or print API keys; read them from the environment or a git-ignored `.env`.

## 4. API reference

| Endpoint | Method | Purpose |
| :-- | :-- | :-- |
| `/tasks` | GET | List task ids, names, difficulty |
| `/reset` | POST `{"task_id": "task_easy"}` | Start an episode, returns an observation (defaults to `task_easy`) |
| `/step` | POST `{"action_type": "...", "parameters": {...}}` | Returns `observation`, `reward`, `done`, `info` |
| `/state` | GET | Internal state (KB, users, orders) for debugging |
| `/grade` | POST | Score the current episode, `0.0-1.0` |

**Actions:** `search_kb {query}`, `get_user {user_id}`, `get_order {order_id}`,
`reply {message}`, `resolve {}` (ends the episode).

**Observation fields:** `ticket_id`, `description`, `status`, `last_action_result`, `kb_results`,
`user_data`, `order_data`, `messages_sent`.

## 5. Tasks and what the grader wants

| id | Difficulty | Winning behaviour |
| :-- | :-- | :-- |
| `task_easy` | easy | `search_kb` password, `reply` containing `https://example.com/reset`, `resolve` |
| `task_medium` | medium | `get_order order_999`, `search_kb` refund policy, `reply` that the order (2026-03-15, ticket date 2026-04-20) is **outside the 30-day window and not eligible**, `resolve` |
| `task_hard` | hard | `search_kb` technical support, `reply` asking for **both** logs and OS version, `resolve` |

Grading rules worth knowing when diagnosing a low score:
- Resolving without real work scores 0 (the resolve bonus only counts after the key action).
- Telling the refund customer they are eligible is wrong and scores at most 0.4.
- Repeating an identical action gives no reward (-0.02), so loops do not help.
- Per-step rewards are shaping signals; the `/grade` score is the real result.

## 6. Extending

- New task: add a dict plus grader class to `TASKS` in `server/tasks.py` (subclass `BaseGrader`),
  and list it in `openenv.yaml`.
- New data: edit the `kb`, `users`, `orders` dicts in `server/environment.py`.
- New action: add a branch in `SupportAgentEnv.step` and the enum in `openenv.yaml` and `models.py`.
- After any change, rerun section 2 and add a test in `tests/test_env.py`.

## Limitations

- One global episode per server process (no session IDs): run one agent at a time.
- Graders are keyword-based, so unusual but correct phrasing can be under-scored.
- `src/` and `server.ts` are an optional React dashboard with its own mock backend (`npm run dev`); it is not needed for evaluation.
