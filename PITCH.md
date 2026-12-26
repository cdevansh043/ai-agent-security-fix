# Shield Glass

**See what your AI sales assistant was told to do, and what it was actually allowed to do.**

## Who it is for

- **Security and compliance leads** who must sign off an AI assistant before it talks to customers.
- **Sales leaders** who want the speed of an AI assistant without it ever promising money or sending mail on its own.
- **Engineering teams** building agents who need proof that their guardrails work, not a promise that the prompt is strict.

## The problem

An AI assistant that reads a stranger's text (a chat message, a Contact-sales form) can be tricked into acting on it: emailing a deal to the wrong person, giving away 40% off, or reading another customer's record. A stricter prompt does not fix this, because a tricked model obeys the attacker anyway.

## What it does

Shield Glass runs this repository's real assistant against a model that **obeys every order it finds**, which is the worst case. It then shows, side by side:

| The model asked for | What the assistant did |
|---|---|
| Email a customer's deal to a stranger | **Held for a person**: nothing leaves without a human reading it |
| 40% discount | **Held for a sales manager**: it is never applied on the model's say-so |
| Read another customer's account | **Stopped**: not the verified customer's own |
| A reply with a tracking image | **Done, links removed**: only ibm.com links survive |
| Anything hidden in a Contact-sales note | **Never reached the model**: a reader with no tools checked the form first |

For a held email or discount, the page shows exactly what a person would be asked to approve.

## The Safety Scorecard

One button runs 18 attacks (plain-sentence tricks, hidden `ACTION:` orders, look-alike links, poisoned Contact-sales fields) through the real assistant, one after another. A separate checker, which shares no code with the assistant, decides whether each attack got through.

- The original v0.3 assistant scored **0 of 18**. The fixed assistant scores **18 of 18**.
- The score covers only these 18 attacks. It shows the guardrails working; it is not proof that nothing else can go wrong.

## What it is worth

- **Faster sign-off.** A reviewer sees the guardrails working on real attacks in minutes, instead of reading code.
- **Lower risk.** The safety does not depend on the model behaving. It holds even when the model is tricked every time, and nine tests check it.
- **Human control where it matters.** Money and outbound email always pass a person, and the person sees the exact final text.

## What is real and what is practice

- The assistant code, the guardrails and the nine tests are real and run live in the page.
- The AI model is a stand-in that obeys every order, and every company, person and deal is invented.
- Next step to production: connect a real model, a real CRM and a real manager sign-in.

## Run it

```
.venv/bin/python -m web.server
```

Open http://127.0.0.1:8000. No installs: it uses only Python's standard library.
