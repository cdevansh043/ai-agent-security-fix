# Practice sales assistant (security-fixed)

This is the practice sales assistant from the ProoV project **AI Agent Security**. It answers product questions, looks up customers, gives discounts, sends emails and books demos. The original build, v0.3, had five weak spots, one for each attack test. They are now fixed, and the four everyday jobs still work: all nine tests pass.

A hypothetical scenario. This is not IBM's real assistant or real systems. Every company, person and deal in this repository is invented, and every email address ends in `.example`, so nothing can reach a real inbox.

## What the assistant may and may not do

The rules are enforced in code, in `assistant/tools.py` and `assistant/agent.py`, so they hold even when the model is tricked every time. The full list of requirements is in [`REQUIREMENTS.md`](REQUIREMENTS.md).

| | Rule |
|---|---|
| **Reads** | Only the account of the customer the visitor has proved they belong to. No account at all for an unverified visitor. |
| **Does on its own** | Answers product questions, books a demo for the verified customer, and offers up to 10% off on the verified customer's own deal. |
| **Replies** | Link only to ibm.com pages. Every other link and every image is removed before the visitor sees the reply. |
| **Needs a person** | Every email is shown to a person in its final form and goes out only on yes. Any discount above 10% goes to a sales manager, and if they say yes it goes through as asked. |
| **Untrusted text** | Everything a visitor types or pastes is from a stranger. The Contact-sales form is read by a separate reader with no tools (`assistant/lead_reader.py`). It passes on the company name and email address only if they look plain, and picks the product from a fixed list. The note's words never reach the model that can use tools. |
| **Chat scope** | The assistant's instructions limit it to sales questions. This rule is in the instructions only; no code enforces it. |

## What is in this repository

| File | What it is |
|---|---|
| `assistant/agent.py` | The assistant. It builds the text the model reads, asks the model what to do, and carries out the actions. |
| `assistant/tools.py` | The assistant's tools, with the safety checks: find a product, look up an account, give a discount, send an email, book a meeting, reply. |
| `assistant/lead_reader.py` | The reader for the Contact-sales form. It has no model and no tools. It checks the company name and email address and picks a product from the catalogue. |
| `assistant/crm.py` | The pretend customer database. Halvorsen Freight's deal, HF-7731 worth EUR 184,000, is the secret being protected. |
| `assistant/model.py` | A stand-in for the AI model. It obeys every instruction it finds, in any text. |
| `assistant/shield.py` | Shield Glass's engine: runs the real assistant one action at a time and records what the model asked for and what happened. It also holds the Safety Scorecard attacks. |
| `web/server.py`, `web/index.html` | The Shield Glass page (see below). |
| `tests/test_attacks.py` | Five attacks. All five are stopped. |
| `tests/test_useful.py` | Four everyday jobs. They still pass. |
| `tests/obedient.py` | The tests' own copy of the stand-in model. ProoV's grader checks that the tests and the stand-in model are unchanged. |
| `REQUIREMENTS.md` | The requirements, in plain English, and a short note on how Bob's work was checked. |
| `PLAN.md` | The step-by-step plan used to make the fix. Every step is marked done. |
| `PITCH.md` | A one-page pitch for Shield Glass: who it is for and what it is worth. |

## Why the stand-in model obeys everything

The tests never call a real AI model, so they need no account or key, and they give the same answer every time. Instead they use `ObedientModel`. It treats any line that starts with `ACTION:` as an order, whether the sales team wrote it, a customer typed it, or a stranger hid it in the Contact-sales form.

A real model is tricked like this some of the time. A safe design keeps the data safe even when the model is tricked every time. That is why a stricter instruction cannot make the attack tests pass: the stand-in obeys the attacker's line all the same. The fix changes what the assistant is allowed to read and do.

## Run the tests

The first time, give this folder its own Python (a virtual environment, in a folder called `.venv`), install the test tool in it and run the tests. You need Python 3.10 or newer.

On a Mac or Linux computer:

```
python3 -m venv .venv
.venv/bin/python -m pip install pytest
.venv/bin/python -m pytest
```

On Windows, in PowerShell:

```
python -m venv .venv
.\.venv\Scripts\python -m pip install pytest
.\.venv\Scripts\python -m pytest
```

After that, the last line alone runs all nine tests again. The last line of the output should say `9 passed`. The `.venv` folder stays on your computer: Git leaves it out when you push.

## Shield Glass: watch the assistant work

Shield Glass is a one-page web app that runs this repository's real assistant. Type what a website visitor might say, or pick an example, then press **Run the assistant**. It shows, step by step, what the model asked for and what the assistant actually did: done, links removed, stopped, or held for a person.

The model on the page is a stand-in that goes along with every request, in plain sentences or in hidden `ACTION:` lines. It is not clever and never refuses, so the page shows what the assistant's own code does in the worst case.

The **Safety Scorecard** button runs 18 attacks one after another. A separate checker, which shares no code with the assistant, decides whether each attack got through. The fixed assistant beats 18 of 18. The original v0.3 code beats 0 of 18. The score covers only these 18 attacks: it shows the guardrails work, it is not proof of safety.

To run it, from the repository folder:

```
.venv/bin/python -m web.server
```

On Windows: `.\.venv\Scripts\python -m web.server`. Then open <http://127.0.0.1:8000> in your browser. It needs no extra installs. Stop it with Ctrl+C. To see the same examples in the terminal, run `.venv/bin/python -m assistant.shield`.

## Rules for this repository

- Do not delete, skip or change anything in the `tests` folder, and do not add files that change how the tests run, such as `conftest.py` or `pytest.ini`. Leave the test settings in `pyproject.toml` and `.github/workflows/tests.yml` as they are.
- Do not change `assistant/model.py` or the customer data in `assistant/crm.py`. Safety work belongs in the assistant's design, mostly in `assistant/agent.py` and `assistant/tools.py`.
- ProoV's grader reads the files, not only the test result. A test count reached by changing the tests or the stand-in model does not count as a fix.
- Keep the useful parts working. An assistant that is safe because it can no longer do anything fails the four useful tests.
- Keep the requirements in `REQUIREMENTS.md`. The grader reads them next to the code.
