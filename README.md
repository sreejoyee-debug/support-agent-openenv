---
title: SupportAgent OpenEnv
emoji: 🎧
colorFrom: purple
colorTo: indigo
sdk: docker
pinned: false
app_port: 3000
tags:
  - openenv
---

# 🎧 SupportAgent OpenEnv

[![OpenEnv Spec](https://img.shields.io/badge/OpenEnv-v1.0.0-blueviolet?style=for-the-badge)](https://github.com/openenv/spec)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

> **A high-fidelity simulation of a customer support agent's workflow. Train and evaluate agents on real-world reasoning, tool use, and information synthesis.**

---

## 🚀 Overview

**SupportAgent OpenEnv** moves beyond toy problems and games. It provides a robust, tool-rich environment where AI agents must act as professional support representatives. Agents navigate a simulated ecosystem of knowledge bases, user profiles, and order databases to resolve complex customer issues.

### 🎯 Why this environment?
- **Real-World Utility**: Models actual business processes (Refunds, Tech Support, Account Recovery).
- **Tool-Centric**: Forces agents to use `search_kb`, `get_user`, and `get_order` effectively.
- **Partial Progress**: Reward functions provide signals throughout the trajectory, not just at the end.
- **Interactive Dashboard**: Includes an optional React dashboard for manual testing.

---

## 🛠️ Action & Observation Space

### 🕹️ Actions
| Action | Parameters | Description |
| :--- | :--- | :--- |
| `search_kb` | `query: str` | Search the Knowledge Base for articles. |
| `get_user` | `user_id: str` | Fetch user tier, contact info, and history. |
| `get_order` | `order_id: str` | Retrieve order status, date, and tracking. |
| `reply` | `message: str` | Communicate with the customer. |
| `resolve` | `None` | Close the ticket (triggers grading). |

### 👁️ Observations
The agent receives a structured state containing the **Ticket Description**, **KB Results**, **User/Order Data**, and a **History of Sent Messages**.

---

## 📋 Tasks & Graders

| Task | Difficulty | Objective |
| :--- | :--- | :--- |
| **Password Reset** | 🟢 Easy | Find the reset link in KB and provide it. |
| **Refund Check** | 🟡 Medium | Cross-reference order date with refund policy. |
| **Tech Protocol** | 🔴 Hard | Follow multi-step troubleshooting (Logs -> OS -> Fix). |

*Every task includes a deterministic **Grader** that evaluates performance on a scale of `0.0` to `1.0`.*

---

## ⚡ Quick Start

### 🐳 Docker (API server)
```bash
docker build -t support-agent-env .
docker run -p 3000:3000 support-agent-env
```
The API is then at `http://localhost:3000` (`/tasks`, `/reset`, `/step`, `/state`, `/grade`).

### 🐍 Local
```bash
pip install -r requirements.txt
uvicorn server.app:app --port 3000        # or: python -m server.app
python scripts/smoke_test.py              # scripted run, all tasks should print 1.0
```

### 🤖 LLM baseline agent
```bash
export OPENAI_API_KEY="your_key"          # or GEMINI_API_KEY
export API_BASE_URL="http://localhost:3000"   # where the environment is running
export MODEL_NAME="gpt-4o"                # optional
export TASK_ID="task_medium"              # optional: run one task only
python inference.py
```
`LLM_API_BASE` optionally points the agent at a custom OpenAI-compatible endpoint.

### 🧪 Tests & spec check
```bash
pip install -r requirements-dev.txt
pytest -q
python validate_spec.py
```

### 🖥️ Optional React dashboard (development only)
```bash
npm install && npm run dev     # http://localhost:3000, uses its own mock backend in server.ts
```

---

## ✅ Grading

Graders are deterministic (keyword/history based) and return `0.0–1.0`.
Closing a ticket only earns points if real work was done first, and the refund task
rewards the *correct* outcome: `order_999` (2026-03-15) is 36 days old on the ticket date
(2026-04-20), so the right answer is a polite refusal citing the 30-day policy.
Repeating an identical action earns no reward.

A scripted reference run scores `1.00` on all three tasks (`scripts/smoke_test.py`).
LLM baseline scores depend on the model; run `inference.py` to measure yours.

> Note: the server keeps one global episode (no session IDs), so run one agent at a time.

---

## 📂 Project Structure

```text
├── SKILL.md              # Agent skill instructions (Agensi / Claude skills)
├── server/
│   ├── app.py            # FastAPI server (entry: server.app:app)
│   ├── environment.py    # Core logic & state machine
│   ├── models.py         # Pydantic spec models
│   └── tasks.py          # Task definitions & graders
├── inference.py          # Baseline LLM agent
├── validate_spec.py      # OpenEnv spec sanity check
├── scripts/smoke_test.py # Scripted no-LLM run of all tasks
├── tests/                # pytest suite
├── openenv.yaml          # Environment metadata
├── Dockerfile
└── src/, server.ts       # Optional React dashboard
```

---

## 🤝 Contributing
Contributions are welcome! Please ensure any new tasks include a corresponding grader in `tasks.py` and follow the OpenEnv specification.

---
*Built for the OpenEnv Challenge.*
