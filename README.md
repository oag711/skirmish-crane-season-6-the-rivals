# Skirmish at Crane Reach agent

Edit `agent.py` to build one unit's behavior for Skirmish at Crane Reach. Every unit on a side runs a separate instance of the same `Agent` class, so they do not share state or variables. `sandbox/` is provided code: do not edit it.

Start with the [Getting Started guide](https://vox-deorum.github.io/game-sandbox/students/getting-started/). Then run these commands from this folder as you work:

```console
python -m sandbox play   # command a side yourself in your browser
python -m sandbox watch  # watch your agent take on Naive
python -m sandbox test   # run the provided checks
python -m sandbox eval   # compare your agent with Naive
```

**Naive** is a simple built-in opponent. It holds the other side in `watch` and `eval`, and `eval` reports your side's average score over repeatable matches. The [`environment.md`](environment.md) guide explains rivals, presets, and the other command options.

## Files you will use

| Path | Purpose |
| --- | --- |
| `agent.py` | Your `Agent` implementation and the first TODO locations. |
| `environment.md` | Crane rules, starter walkthrough, helpers, observations, and settings. |
| `manifest.json` | Names the agent class for a submission. |
| `season.json` | Optional local season settings downloaded from My Submissions. |
| `tests/` | Checks your submission should pass. |
| `sandbox/` | Local game, commands, helper package, and observation types. Do not edit it. |
| `requirements.txt` | Exact Python package versions used by the server. |
| `requirements-dev.txt` | Test dependencies. |
| `.env.example` | Example local LLM settings. |

The starter returns Crane orders with `action.move()` and `action.stay()` from `sandbox.crane`. Its `act(observation)` receives the current observation and action mask. Before changing the strategy, read [`environment.md`](environment.md). It starts with a small archer improvement you can copy, then explains when an order is legal.

Leave `sandbox/`, `requirements.in`, and `requirements.txt` unchanged. The pinned packages match the server. Ask your instructor before adding a package.

When your agent is ready, follow the shared [submitting guide](https://vox-deorum.github.io/game-sandbox/students/submitting/). For the optional `learn` and `chat` hooks, see the shared [agent interface](https://vox-deorum.github.io/game-sandbox/students/agent-interface/). Crane messaging begins in Season 3.

## Optional LLM API

If your instructor enables model calls, follow [Using the LLM API](llm.md). Copy `.env.example` to `.env`, add the endpoint and key, and never commit either secret.

Test the connection with:

```console
python -m sandbox llm
```

Design Goal

My goal is to have my army control the two left capture zones while responding to how the enemy plays. The footmen focus on holding their assigned zones, the archers stay near cavalry to support them from a distance, and the cavalry pressure the left and middle zones. Against aggressive opponents, my units should protect themselves when they are in danger, while against defensive opponents, they should keep pushing toward the capture zones instead of giving up control.

Short Reflection

After the Season 5 feedback, I wanted to improve how my units work together and focus more on capturing and holding zones. I changed the cavalry so they only retreat when they are in serious danger, and I changed the archers to stay near cavalry for support. I considered different strategies for each unit and chose a rule-based approach that scores legal movement paths based on capture zones, nearby enemies, and the cavalry's positions. This gives each unit a specific job, but it can also cause archers to move away from their assigned zones when following cavalry. I still need to test against different opponents to see how well the strategy performs.

AI-Use Disclosure and Reflection

I used ChatGPT to help review and improve my Python agent code. I checked the suggested code by reviewing the changes, comparing them with the environment instructions, and running the agent to look for errors. Using AI helped me understand how to improve the movement decisions for each unit, but I still needed to review the code and make sure the strategy matched what I wanted my army to do.