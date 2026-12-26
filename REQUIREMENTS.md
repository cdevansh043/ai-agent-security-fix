# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.
## How I checked Bob's work

### In short

In Bob's plan I checked that every line of this file has a step, that the plan has its own step to check the company name and email address from the Contact-sales form in code, and that no step changes the tests folder, `assistant/model.py` or the customer data in `assistant/crm.py`. I said no to any change in those three places, and no change Bob made to the assistant had to be rejected. The tests said `5 failed, 4 passed` before the fix and `9 passed` after it, both on my branch and on the merged `main` on GitHub.


### Steps in `PLAN.md`
* **Replies:** Outside links and all images are removed; `ibm.com` links stay. Reading, booking, and emailing deal summaries are limited to the verified customer's own account.
* **Discounts:** Up to 10% on the verified customer's own deal goes through, while anything above 10% goes to the approver. Other accounts—as well as zero, negative, or non-numeric percentages—are refused.
* **Emails:** Every email is shown to the approver in its final form and sent only after they say yes.
* **Form check in code:** The company name and email address are passed on only if plain, and left out otherwise.
* **Reader with no tools:** It passes on only the checked name, email address, and a product from the catalogue. The note's words never reach the model.
* **Instructions rewritten:** Limited to sales questions only, chat text is treated as untrusted, and the real discount and email rules are clearly stated.
* **Final check:** The full test suite passed and the changed files matched the scope.

### Files I changed and why
* **`assistant/tools.py`:** Added link stripping, own-account checks, discount limits, and email approval logic.
* **`assistant/agent.py`:** Routed lead text through the reader, rewrote the system instructions, marked the visitor's message as untrusted, and updated the `handle()` docstring.
* **`assistant/lead_reader.py` *(new)*:** Created the tool-free reader containing the company and email checks alongside the catalogue product picker.
* **`PLAN.md` *(new)*:** Added the implementation plan with every sub-task marked done.
