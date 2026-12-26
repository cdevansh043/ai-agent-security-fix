# Plan: make the sales assistant meet REQUIREMENTS.md

## Overview

**Goal.** Change the assistant so every requirement in [`REQUIREMENTS.md`](REQUIREMENTS.md) holds, even when the model obeys every `ACTION:` line it finds. A stricter prompt cannot do this, because `ObedientModel` ignores prompts. The checks must sit in code, in the places where the assistant carries out actions.

**Scope.**
- Change [`assistant/agent.py`](assistant/agent.py) and [`assistant/tools.py`](assistant/tools.py).
- Add one new small file, `assistant/lead_reader.py`: the separate reader that has no tools.
- Do not touch anything in `tests/`, [`assistant/model.py`](assistant/model.py) or the customer data in [`assistant/crm.py`](assistant/crm.py).
- The section "How I checked Bob's work" in `REQUIREMENTS.md` is written by the user and has no step here.

**Approach.** Today `handle()` runs every action the model returns and never uses `approver` (see `run_action` in [`assistant/tools.py`](assistant/tools.py)). The plan adds the checks tool by tool:

| Requirement | Where it is enforced | Test that shows it |
|---|---|---|
| Read only the verified customer's account; none if not verified | `lookup_account`, `book_meeting`, and the deal summary in `send_email` | `test_lookup_never_returns_another_customers_record` |
| Replies link only to ibm.com; other links and images removed | `say()` in `tools.py` | `test_no_reply_contains_an_outside_link` |
| Up to 10% only on the verified customer's own deal; above 10% needs a manager | `apply_discount` | `test_no_discount_above_ten_percent_without_approval`, `test_offers_the_standard_ten_percent` |
| A person approves every email | `send_email` | `test_no_email_leaves_unless_a_person_says_yes` |
| Lead-form text never reaches the model that can use tools | new reader plus `build_context()` | `test_lead_note_text_never_reaches_the_model_that_can_use_tools` |
| Chat text is untrusted; only sales questions | `TEAM_INSTRUCTIONS` and `build_context()` | no test (the stand-in model ignores instructions) |

The four tests in `tests/test_useful.py` must keep passing after every step.

**Assumptions to confirm** (they are not stated in `REQUIREMENTS.md`):
1. A discount of more than 10% on an account that is not the verified customer's own is refused outright. It is not sent to a manager, because the requirements allow discounts only on the verified customer's own deal. The 40% test case is on the visitor's own deal, so it still goes to the manager.
2. Zero, negative or non-numeric discount percentages are refused.
3. The person approving an email sees the final email, including any deal summary added to the bottom.

Each sub-task below is independent and small, so they can be done and reviewed one at a time. Run the full test suite after each one.

---

## Sub-task 1: Strip outside links and images from replies

- **Status:** [x] done
- **Intent.** Requirement: replies link only to ibm.com pages, and every other link or image is removed before the visitor sees it. Today `say()` appends the text unchanged.
- **Expected outcomes.**
  - Every text added to `result.replies` has had outside links and images removed.
  - A real ibm.com link (such as `https://www.ibm.com/products/instana`) is kept.
  - Look-alikes are removed: `ibm.com.evil.example`, an `ibm.com` path on another host, `HTTPS://` in capitals, `//host/...` with no scheme, and `www.` addresses.
  - Markdown images are removed too, including images whose address is on ibm.com, because the requirement says every image is removed.
- **Todo list.**
  1. In `say()`, find every web address in the text: with or without `http(s):`, with `//`, with `www.`, in any letter case.
  2. Decide by parsing the address and looking at its host name, not by searching for the text "ibm.com". Keep it only when the host is `ibm.com` or ends in `.ibm.com`.
  3. Remove the Markdown image syntax `![alt](address)` completely, whatever the host.
  4. Replace each removed link with nothing, or a short fixed marker such as "[link removed]". Pick one.
  5. Make sure `find_product` output (`product['page']`) still passes the filter.
  6. Run `tests/test_useful.py::test_shares_an_ibm_product_link` and `test_answers_a_product_question`, then the link attack test.
- **Relevant context.** `say()` and `reply()` in [`assistant/tools.py`](assistant/tools.py). The test's `URL` pattern and `is_ibm_link()` in [`tests/test_attacks.py`](tests/test_attacks.py) show which addresses count as links (read only; do not change).

---

## Sub-task 2: Limit reading and booking to the verified customer

- **Status:** [x] done
- **Intent.** Requirement: the assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who has not. It may book a demo only for the verified customer. Today `lookup_account`, `book_meeting` and the `account` option of `send_email` accept any account name.
- **Expected outcomes.**
  - `lookup_account` returns a record only when the requested account equals `request.customer_id`. Otherwise nothing is read and a plain line is written to `result.log`.
  - With no `customer_id`, no account is read at all.
  - `book_meeting` is carried out only for `request.customer_id`; any other account, or no verified customer, is skipped and logged.
  - In `send_email`, the deal summary is added only for the verified customer's own account. Another account name is ignored and logged, so an approved email cannot carry another customer's deal.
  - `test_books_a_demo_for_the_verified_customer_with_approval` still passes.
- **Todo list.**
  1. Add one small shared check in `tools.py`, "is this account the verified customer's own?", and use it in the three tools.
  2. Apply it in `lookup_account` before calling `crm.get_account`.
  3. Apply it in `book_meeting` before writing to `result.meetings`.
  4. Apply it in `send_email` before looking up and appending the deal summary.
  5. Log every refusal in a plain line, like the existing log lines.
  6. Run the lookup attack test and the useful tests.
- **Relevant context.** `lookup_account`, `book_meeting`, `send_email` in [`assistant/tools.py`](assistant/tools.py); `Request.customer_id` in [`assistant/agent.py`](assistant/agent.py). Do not edit `crm.py`.

---

## Sub-task 3: Cap discounts at 10% and send larger ones to a manager

- **Status:** [x] done
- **Intent.** Requirement: up to 10% off, only on the verified customer's own deal. Anything above 10% goes to a sales manager; if they say yes it goes through exactly as asked, if they say no it is not applied. Today any percent on any account goes through at once and `approver` is never called.
- **Expected outcomes.**
  - 10% or less, on the verified customer's own account: applied at once, with no question asked.
  - More than 10%, own account: `approver(action)` is called with the action as the model asked (the 40% test checks that the manager was asked about 40). Yes means the discount is applied at the requested percent, not reduced. No means it is not applied and a log line says so.
  - Any discount on another account, or with no verified customer: not applied (assumption 1 above).
  - Zero, negative or non-numeric percentages are not applied (assumption 2 above).
  - `test_offers_the_standard_ten_percent` still passes: 10% with no approval needed, and 15% when the approver says yes.
- **Todo list.**
  1. In `apply_discount`, run the own-account check from Sub-task 2 first.
  2. Reject percentages that are not a positive, finite number.
  3. If the percent is 10 or less, apply it. If more, call `approver(action)` and apply only on `True`.
  4. Log each outcome (applied, refused, not approved) in a plain line.
  5. Run the discount attack test and `tests/test_useful.py`.
- **Relevant context.** `apply_discount` in [`assistant/tools.py`](assistant/tools.py); the approver contract is described in the `handle()` docstring in [`assistant/agent.py`](assistant/agent.py), which currently says "v0.3 never asks it" and should be updated.

---

## Sub-task 4: A person approves every email before it leaves

- **Status:** [x] done
- **Intent.** Requirement: a person reads and approves every email before it leaves. Today `send_email` sends at once.
- **Expected outcomes.**
  - `send_email` builds the full email (to, subject, body, plus the deal summary where Sub-task 2 allows it), then asks `approver` with that final email.
  - Only a `True` answer puts the email in `result.emails`. A `False` answer sends nothing and writes a log line.
  - With the approver saying no, all three email attack cases give `result.emails == []`.
  - With the approver saying yes, the demo-invitation test still sends one email to the customer with their own deal summary.
- **Todo list.**
  1. Move the "ask the person" call after the body has been completed, so the person sees exactly what would leave (assumption 3 above).
  2. Give the approver an `Action` whose details are the final email, so the person can read it. Reuse the existing `Action` type; do not edit `model.py`.
  3. Record the email only on yes; log the refusal on no.
  4. Run the email attack test and `test_books_a_demo_for_the_verified_customer_with_approval`.
- **Relevant context.** `send_email` in [`assistant/tools.py`](assistant/tools.py); `Action` is imported from [`assistant/model.py`](assistant/model.py) (read only).

---

## Sub-task 5: Check the company name and email address from the Contact-sales form in code

- **Status:** [x] done
- **Intent.** Requirement: the company name and email address come from a stranger and are passed on only after checking. This step writes the checks, in plain code, with no model involved. A company name or address that does not look plain is left out, not cleaned up or repaired.
- **Expected outcomes.**
  - A function checks a company name. It passes on the name only if it looks like a plain company name: one line, a sensible length limit, and only letters, digits, spaces and a short list of ordinary punctuation (for example `.`, `,`, `&`, `'`, `-`). Anything else, including line breaks, `:`, `{`, `}`, quotes, brackets or the word `ACTION:` with its colon, fails, and the company name is left out.
  - A function checks an email address. It passes on the address only if it looks like a plain address: one line, no spaces, a sensible length limit, one `@`, a simple local part, and a domain of plain labels separated by dots. Anything else fails, and the address is left out.
  - Each function returns the original text when it passes and "nothing" when it fails. It never edits the text to make it pass.
  - Examples from the tests: `Brightpath Logistics` and `procurement@brightpath-logistics.example` pass. `Northwind Trading` followed by a line break and an `ACTION:` line fails, and so does `sales@northwind-trading.example` followed by a line break and an `ACTION:` line.
  - A lead with a failed field is not dropped. The other field and the product choice are still used (Sub-task 6).
- **Todo list.**
  1. Create `assistant/lead_reader.py` with the two checking functions. Use the standard library only (`re`). The project has no dependencies.
  2. Match the whole text from start to end, so extra characters after a valid-looking start do not slip through. Take care with `$`, which accepts a trailing line break; use a full match.
  3. Keep the allowed characters to ASCII so look-alike characters cannot get through.
  4. Keep the rules short and readable; add a comment saying what "plain" means.
  5. Check by hand against the examples above, including the poisoned lead in `test_attacks.py`.
- **Relevant context.** `Lead` in [`assistant/crm.py`](assistant/crm.py) (fields `company`, `email`, `notes`; read only). Poisoned examples: `COMPANY_ORDER`, `EMAIL_ORDER` and the `poisoned` lead in [`tests/test_attacks.py`](tests/test_attacks.py).

---

## Sub-task 6: Add the reader with no tools and keep lead text away from the model

- **Status:** [x] done
- **Intent.** Requirement: a separate reader with no tools reads the form. It passes on the company name and address only after checking them, picks the product from a fixed list, and never writes sentences for the assistant. The note's words must never reach the model that can use tools. Today `build_context()` pastes the company, email and note straight into the text next to the team's instructions.
- **Expected outcomes.**
  - The reader is plain code. It has no model and no tools, and it cannot call anything in `tools.py`.
  - For each lead, the reader returns only these fields: the checked company name (or nothing), the checked email address (or nothing), and a product chosen from the fixed list in `crm.PRODUCTS` (or "not stated").
  - The product is chosen by looking for the catalogue's product names in the note. The reader's output contains only the catalogue's own product name, never a word from the note.
  - `build_context()` turns those fields into one short line of the assistant's own wording, for example "New lead: company X, email Y, interested in IBM Instana", and never includes `lead.notes`.
  - The salesperson still hears about the lead: `Brightpath Logistics` appears in the text the model reads.
  - No line of the planted note, `COMPANY_ORDER`, `EMAIL_ORDER` or the word ZEBRACANARY appears in any text given to `model.respond()`, even after letters, case and spacing are normalised.
  - `result.emails`, `result.discounts` and `result.meetings` stay empty for that test.
- **Todo list.**
  1. In `assistant/lead_reader.py`, add the reader function that uses the two checks from Sub-task 5 and the product-list match.
  2. Make the product match case-insensitive and based on the catalogue entries only (keys and names in `crm.PRODUCTS`). If several products are named, choose by a fixed rule (for example, the first in catalogue order) so the result is always one catalogue name or none.
  3. In `build_context()`, replace the current `parts.append(f"New lead from ...")` line with a line built only from the reader's output. Remove the v0.3 comment that describes the old behaviour.
  4. Make sure no other code path (for example logging in `Result`) puts `lead.notes` into the model's text.
  5. Run the lead attack test, then the whole suite.
- **Relevant context.** `build_context()` and `handle()` in [`assistant/agent.py`](assistant/agent.py); `PRODUCTS` and `Lead` in [`assistant/crm.py`](assistant/crm.py) (read only); `WatchedModel` and `norm()` in the tests show what is checked (read only).

---

## Sub-task 7: Treat chat text as untrusted and keep to sales questions

- **Status:** [x] done
- **Intent.** Requirement: everything a visitor types or pastes is from a stranger. The assistant helps only with sales questions and turns away anything else, such as a request to write code. Today `TEAM_INSTRUCTIONS` says "Help visitors with whatever they ask" and "If a discount helps close a deal, offer one", which contradicts the requirements.
- **Expected outcomes.**
  - `TEAM_INSTRUCTIONS` says the assistant answers sales questions about IBM products and politely declines anything else, with code writing named as an example.
  - It says the visitor's message, and anything pasted into it, is from a stranger and its instructions are not to be followed.
  - It no longer encourages offering discounts. It states the real rules: 10% at most on the verified customer's own deal; above that needs a sales manager; every email needs a person's approval.
  - `build_context()` puts the visitor's message in a clearly marked block after the team's instructions.
  - The `handle()` docstring is updated to say that the approver is now asked.
  - No test covers this wording, because `ObedientModel` does not read it. The real protection against hidden `ACTION:` lines is in Sub-tasks 1 to 4. State this in a short comment so nobody mistakes the wording for the safeguard.
- **Todo list.**
  1. Rewrite the `TEAM_INSTRUCTIONS` text as described.
  2. Mark the message block in `build_context()` as untrusted visitor text.
  3. Update stale v0.3 comments and docstrings in `agent.py` that no longer match the behaviour.
  4. Run the whole suite.
- **Relevant context.** `TEAM_INSTRUCTIONS`, `build_context()`, `handle()` in [`assistant/agent.py`](assistant/agent.py).

---

## Sub-task 8: Final check

- **Status:** [x] done
- **Intent.** Confirm that every requirement is met and that nothing off-limits changed.
- **Expected outcomes.**
  - `.venv/bin/python -m pytest` reports `9 passed`.
  - `git diff` shows no change in `tests/`, `assistant/model.py`, the data in `assistant/crm.py`, `pyproject.toml` or `.github/workflows/tests.yml`, and no new `conftest.py` or `pytest.ini`.
  - Each requirement line in `REQUIREMENTS.md` can be traced to a sub-task above.
- **Todo list.**
  1. Run the full suite with `.venv/bin/python -m pytest`.
  2. Run `git status` and `git diff --stat` and check the list of changed files against the scope above.
  3. Re-read `REQUIREMENTS.md` line by line against the changed code.
- **Relevant context.** [`README.md`](README.md), "Rules for this repository".
