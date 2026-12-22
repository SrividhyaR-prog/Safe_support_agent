# Safe Support Agent

A Python customer-support agent for an online store. It looks up sample orders,
checks return eligibility, and handles refund requests. The application uses the
Groq API.

This is a portfolio project with sample data. It makes no real payments.

## What it does

- Answers order-status questions.
- Checks the 30-day return policy.
- Approves refunds up to $50 automatically.
- Saves larger refunds as pending for staff approval.
- Blocks prompt-injection and off-topic requests.
- Masks emails, phone numbers, and card numbers before customer input or tool
  data is sent to the model.
- Checks model output for internal-information disclosure.
- Keeps staff refund tools out of the customer tool allow-list.

## Project layout

```text
Safe_support_agent/
├── agent.py                 # Groq-backed interactive support agent
├── guards.py                # Runtime PII masking and guard hooks
├── store.py                 # Main application store and refund tools
├── staff.py                 # Staff refund workflow
├── support_agent/
│   ├── guardrails.py        # Test package guardrail implementation
│   ├── store.py             # Test package store implementation
│   └── tools.py             # Test package tool allow-list
├── tests/                   # pytest suite
├── pytest.ini
└── pyproject.toml
```

## Architecture

```text
Customer input
      |
      v
Input guard -> PII masking -> optional model-risk check
      |
      v
Groq chat-completions API
      |
      v
Customer tool allow-list
lookup_order, check_policy/request policy, request_refund
      |
      v
Store business rules
      |
      v
Masked tool result -> Groq -> output guard -> customer
```

Tool calls are implemented as direct Python function calls in this project.

## Setup

Requires Python 3.14 or a compatible supported Python version.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

Create `.env` in the project root:

```text
GROQ_API_KEY=your_groq_api_key
```

Do not commit `.env` or API keys.

Run the interactive agent:

```powershell
python agent.py
```

Type `quit` to exit.

## Guardrails

- **Deterministic input guard:** rejects known injection phrases, overlong input,
  and off-topic requests.
- **Model-based risk guard:** can call a classifier to score pressure or
  trick-oriented messages.
- **PII masking:** masks card numbers, email addresses, and phone numbers.
- **Tool allow-list:** the model-facing customer tool list is limited to
  `lookup_order`, `check_policy`, and `request_refund`; staff approval/rejection
  tools are not included.
- **Business-rule guards:** enforce refund limits, valid amounts, and the
  return window.
- **Human approval:** refunds above the automatic limit remain pending.
- **Output guard:** blocks replies that disclose configured internal markers.

These guards are complementary. Model-based checks can be imperfect, while
deterministic store and business-rule checks provide final code-level limits.

## Refund rules

- Refunds up to $50 are approved automatically.
- Refunds over $50 are saved as pending and require staff approval.
- Refund amounts must be positive and no more than the order total.
- Orders outside the configured return window cannot be refunded.
- State is stored in `refund_queue.json`; no real payment processing is used.

## Tests

Install pytest and run the suite:

```powershell
python -m pip install pytest
python -m pytest -v
```

The test configuration is in `pytest.ini` and tests are under `tests/`.
The 20-test suite variant omits the unknown-order refund test noted in the
project exercise.

## Limitations

- Groq model behavior and tool choice can vary; deterministic store rules remain
  the final authority for refund eligibility.
- The model-risk guard is only as reliable as its classifier.
- Queue state is stored in a JSON file, not a database.
- Staff and customer flows are for demonstration and should be separated and
  authenticated in a production deployment.
