# Claims Agent

A small command-line assistant that answers questions about insurance claims. It uses the [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python) and Claude's tool use: Claude decides which lookup to run, the app runs it, and Claude answers from the result.

The claims are sample data loaded from `claims.csv`, so no database is needed.

## Setup

You need Python 3.10 or later and an [Anthropic API key](https://platform.claude.com/).

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   On macOS or Linux, activate it with `source .venv/bin/activate`.

2. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the project root:

   ```
   ANTHROPIC_API_KEY=your-api-key
   MODEL=claude-haiku-5-5
   ```

   `MODEL` is optional and defaults to `claude-haiku-5-5`. `.env` is ignored by Git; keep your key out of source control.

## Usage

```
python run.py
```

Ask questions at the `You:` prompt. Type `new` to start a fresh conversation, or `quit` to exit. The conversation is saved in `chat_history.json`, so the agent still remembers it the next time you run it.
Answers appear on screen as the model writes them.

Some things to try:

- `Which claims are open?`
- `What's the status of C103?`
- `Give me the details of C101`, then `Is it still open?`

The agent only discusses insurance claims, and is instructed to keep answers to five sentences or fewer.

## Web API

```
python -m uvicorn api:app --reload
```

Open <http://127.0.0.1:8000/docs> to try it in the browser.

| Endpoint | What it does |
| --- | --- |
| `GET /claims/{claim_id}` | Returns one claim, or 404 if it doesn't exist |
| `POST /ask` | Asks the agent a question and returns the answer with a `chat_id` |

Send the `chat_id` back with the next question to continue the same conversation. If the model can't be reached, the API returns 503.

This is a learning project: the API has no sign-in, so don't expose it to the internet with real data.

## How it works

1. `run.py` passes your question to `ClaimsAgent`, which calls `stream_agent` with the conversation so far and saves it afterwards.
2. `stream_agent` sends the conversation and the tool definitions to Claude, and passes on the text as it arrives.
3. If Claude asks for a tool, the app runs it and sends back the result. This repeats until Claude answers, up to 5 steps per question.
4. If the API can't be reached, the SDK retries automatically. If it still fails, the user sees a short, friendly message and the real error is written to `agent.log`.



### Tools

| Tool | Input | Returns |
| --- | --- | --- |
| `claims_by_status` | `status`: `open` or `closed` | IDs of the matching claims |
| `claim_status` | `claim_id`, e.g. `C101` | The claim's status |
| `claim_details` | `claim_id`, e.g. `C101` | The claim's type, amount (AUD) and status |
| `total_amount` | `ids`, e.g. `["C101", "C102"]` | Total amount (AUD) of those claims |

### Sample data
Each row is checked when the file is loaded. Invalid and duplicate rows are skipped with a message, and the program stops if no row is valid.

| ID | Type | Amount (AUD) | Status |
| --- | --- | --- | --- |
| C101 | motor | 4,200 | open |
| C102 | home | 15,000 | open |
| C103 | motor | 900 | closed |

## Tests

```
python -m pytest
```

The tests cover the tools, the agent loop, the saved history and the web API.. They use a fake model, so they're free to run.

## Project structure

| File | Purpose |
| --- | --- |
| `run.py` | Command-line chat loop |
| `src/agent.py` | System prompt, tool definitions and the agent loop |
| `src/tools.py` | Loads the claims, tool functions and `run_tool` |
| `src/history.py` | Saves and loads the conversation |
| `config.py` | Loads settings from `.env` |
| `src/claims.csv` | Sample claims data |
| `src/models.py` | `Claim` model: the rules for a valid claim |
| `test_cases/` | Tests for the tools and the agent loop |
| `src/claims_agent.py` | `ClaimsAgent` class: asks questions, saves and resets the conversation |
| `src/timing.py` | `timed` decorator: logs how long each tool takes |
| `api.py` | Web API built with FastAPI |

## Adding a tool

1. Write the function in `src/tools.py` and add it to the `TOOLS` dictionary.
2. Add a definition with the same name to the `tools` list in `src/agent.py`. Its `input_schema` properties must match the function's parameter names.

To use real claims, replace the `CLAIM_DETAILS` lookups in `src/tools.py` with calls to your own database or API.

## Example

```
You: What is their total amount?
Agent: I'm not sure which claims you mean...
You: Which claims are open?
Agent: There are two open claims: C101 (motor, AUD 4,200) and C102 (home, AUD 15,000)...
You: What is their total amount?
Agent: The total for the two open claims is AUD 19,200...
```

## What I would improve next

The whole conversation is sent to the model with every question, so long chats
become slower and cost more. I would send only the most recent part of the
conversation, and add a short summary of the older part so that nothing
important is lost.
