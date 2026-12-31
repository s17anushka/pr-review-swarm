# PR Review Swarm

Reviewer agents (bugs, security, tests) review a pull request and share a blackboard that
persists between runs. Built on [irys-stateful-swarms](https://github.com/dl1683/irys-stateful-swarms) (MIT).

- Every finding must quote a line the PR adds. Others are dropped.
- When a reported line disappears, the finding is marked "needs re-check".
  It is resolved only if a verifier agent points to the fixing line.
- A run with a failed model call is marked incomplete and is not saved.

## Setup (Python 3.12 or 3.13)

```bash
git clone https://github.com/dl1683/irys-stateful-swarms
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
