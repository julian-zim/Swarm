# Repository Guidelines

Drain Duel is a single-page card game with a heuristic CPU and a trained reinforcement-learning CPU.

## Project Structure

- `index.html`, `style.css`, and `ui.js` provide the interface and CPU confirmation flow. `game.js` contains the DOM-free rules, emoji card definitions, and Simple CPU. `ai.js` runs the Trained CPU in the browser.
- `ai/engine.py` and `ai/heuristic.py` mirror the JavaScript rules and heuristic. `ai/space.py` mirrors the browser observation encoding and legal-action mask. `ai/runs/` holds checkpoints and training logs.
- `test.js` covers the game engine. `ai/tests/` checks parity between Python and JavaScript.

## Design Decisions

Consult [the design document](references/DesignDocument.md) before changing rules or UI behavior. Apply the latest decision when sections conflict. If an unresolved design choice needs maintainer input, ask and append the question and confirmed answer to the latest section.

## Local Development and Testing

- Open `index.html` directly in a browser. The game has no build step or runtime dependencies.
- Run `node test.js` for rules assertions and AI-vs-AI simulations. Give new assertions descriptive labels and cover rejected moves where relevant.
- Use a project-local `.venv` for Python dependencies. With NumPy, Selenium, Firefox, and geckodriver available, run `.venv/bin/python -m ai.tests.test_parity` for seeded replay and `.venv/bin/python -m ai.tests.test_model_parity` for inference. Set `FIREFOX_BIN` and `GECKODRIVER` if the default Snap paths differ.
- For UI changes, play a duel and check the CPU selector, Confirm flow, and trap prompts.

## Coding Style and Parity

Use two-space indentation and `camelCase` in JavaScript, and four-space indentation and `snake_case` in Python. Mirror rules and policy changes across languages and keep hidden opponent cards out of AI observations. When updating trained weights, use `python -m ai.export <checkpoint>` from the project `.venv` to regenerate `ai/model.js` and `ai/model.json` together.

## Commits and Pull Requests

After each completed source-code change, run the relevant checks, stage only related files, and commit with a short, descriptive subject. Push the commit to the working branch on GitHub (`origin`) and verify the remote branch contains it. If the push is blocked, report the local commit SHA and the blocker.

Use the repository owner's configured Git identity as both author and committer for agent-created commits.

In pull requests, summarize behavior changes and checks run, link related issues when available, and include screenshots for visible UI changes.
