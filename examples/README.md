# Optional live model example

The core labs are offline. `live_model.py` uses the OpenAI Responses API for one text request. Select a model available to your own account and set environment variables `OPENAI_API_KEY` and `OPENAI_MODEL` securely. Run `python examples/live_model.py` only if you consent to possible API charges. The script has not been live-tested; model access and API behavior may change. Never commit your key. See [OpenAI's agent learning track](https://developers.openai.com/tracks/building-agents).

## What the example does

![One LLM call: prompt in, structured output out.](../docs/diagrams/localized/04-llm-foundations.svg)

![Tool calling: the model asks, the tool executes, the result returns.](../docs/diagrams/localized/05-tool-calling.svg)

![The agent loop around the call: decide, act, observe, repeat.](../docs/diagrams/localized/06-agent-loop.svg)
