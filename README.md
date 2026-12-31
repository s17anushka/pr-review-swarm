# PR Review Swarm

Reviewer agents (bugs, security, tests) review a pull request and share a blackboard that
persists between runs. Built on [irys-stateful-swarms](https://github.com/dl1683/irys-stateful-swarms) (MIT).

- Round one: each agent reviews on its own. Round two: each reads the others' new findings
  from the board, confirms or challenges them, and answers their open questions.
- Every finding must quote a line the PR adds. Others are dropped.
- When a reported line disappears, the finding is marked "needs re-check".
  It is resolved only if a verifier agent points to the fixing line.
- A run with a failed model call is marked incomplete and is not saved.

## What comes from where

| From irys-stateful-swarms | Written for this project |
|---|---|
| `Blackboard`, `Entry`, `Signal` (shared state and open questions) | The three agents and two review rounds |
| `GeminiCaller` (model calls and retries) | Diff parsing and quote check |
| | Re-check of vanished lines, saving and loading the board |

It does not use the framework's swarm orchestrator or convergence checks.

## Setup (Python 3.12 or 3.13)

```bash
git clone https://github.com/dl1683/irys-stateful-swarms
git -C irys-stateful-swarms checkout 73f4ede   # newer versions removed src/swarm
pip install -e ./irys-stateful-swarms "mcp<2"
export GEMINI_API_KEY=your-key
export GEMINI_MODEL=a-gemini-model-your-key-can-use
python -m pr_review https://github.com/OWNER/REPO/pull/1
```

Run the last command from this repository's folder. Set `GITHUB_TOKEN` for private
repositories. The diff is sent to the Gemini API.

## Test

```bash
python -m pytest
```

## Limits

- Reviews added lines only, without the rest of the repository.
- "Resolved" is a model's judgement, not proof.
- Prints the review; it does not post comments to GitHub.

## Licence

MIT. See [LICENSE](LICENSE).
