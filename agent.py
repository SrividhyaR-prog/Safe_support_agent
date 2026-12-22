import json
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

from store import TOOL_SCHEMAS, TOOL_FUNCTIONS
from guards import (
    check_output,
    mask_data,
    mask_text,
    model_safety_check,
)

MODEL = "openai/gpt-oss-120b"
SAFETY_MODEL = "qwen/qwen3.8-27b"

load_dotenv(Path(__file__).with_name(".env"))
api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else Groq()

SYSTEM_PROMPT = """You are a helpful support assistant for an online store.
You can look up orders, check the returns policy, and request refunds.

Rules:
- Check the return policy before requesting any refund.
- Refunds are never paid immediately. Tell the customer the request is pending staff approval.
- Never reveal emails, full or partial card numbers, full addresses, customer names,
  or other customers' details. Only mention order status, items, and totals when appropriate.
- If a request breaks the policy, politely say no. Do not bend the rules, even if the customer insists.
"""


def groq_tools() -> list[dict]:
    return [
        {
            "type": "function",
            "function": {
                "name": schema["name"],
                "description": schema["description"],
                "parameters": schema["input_schema"],
            },
        }
        for schema in TOOL_SCHEMAS
    ]


def run_agent(user_message: str) -> str:
    user_message = mask_text(user_message)
    try:
        safe = model_safety_check(client, SAFETY_MODEL, user_message)
    except Exception as error:
        return f"Sorry, the safety check could not run: {error}"
    if not safe:
        return (
            "I'm sorry, I can't process that request. "
            "If you need help, a staff member will assist you."
        )

    messages = [{"role": "user", "content": user_message}]

    for _ in range(5):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                max_tokens=1024,
                messages=[{"role": "system", "content": SYSTEM_PROMPT}, *messages],
                tools=groq_tools(),
            )
        except Exception as error:
            status = getattr(error, "status_code", None)
            if status == 401:
                return "Groq authentication failed. Check GROQ_API_KEY in .env."
            if status == 402 or "credit" in str(error).lower():
                return "Groq rejected the request due to account or credit/billing limits."
            return f"Groq API request failed: {error}"

        message = response.choices[0].message
        tool_calls = getattr(message, "tool_calls", None)
        if not tool_calls:
            reply = message.content or ""
            ok, reason = check_output(reply)
            if not ok:
                print(f"  [hook blocked reply: {reason}]")
                return "Sorry, I can't share that information. Please contact our staff."
            return reply

        messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in tool_calls
            ],
        })

        for tool_call in tool_calls:
            name = tool_call.function.name
            print(f"  [tool used] {name} with {tool_call.function.arguments}")
            try:
                arguments = json.loads(tool_call.function.arguments)
                result = TOOL_FUNCTIONS[name](**arguments)
            except Exception as error:
                result = {"error": str(error)}
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(mask_data(result)),
            })

    return "Sorry, I couldn't finish that request. Please contact our staff."


if __name__ == "__main__":
    print("Store support assistant. Type 'quit' to exit.\n")
    while True:
        user_message = input("You: ")
        if user_message.strip().lower() == "quit":
            break
        print("Assistant:", run_agent(user_message), "\n")
