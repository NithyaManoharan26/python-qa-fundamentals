# AI Trading App API Response Validator
# Zerodha Kite API project
import json

# ──  Anthropic/LLM API returns ──────────
# when your trading assistant processes an order request
# Nested JSON — response inside response

raw_api_response = '''
{
    "id": "msg_01XFDUDYJgAACzvnptvVoYEL",
    "model": "claude-sonnet-4-6",
    "stop_reason": "end_turn",
    "usage": {
        "input_tokens": 142,
        "output_tokens": 89,
        "cache_read_input_tokens": 120
    },
    "trade_result": {
        "status": "executed",
        "ticker": "RELIANCE",
        "quantity": 50,
        "price": 2450.75,
        "order_type": "market",
        "account_id": "ACC-7291"
    },
    "content": [
        {
            "type": "text",
            "text": "Buy order executed for 50 shares of RELIANCE at ₹2,450.75"
        }
    ]
}
'''

# ── Step 1: Parse the JSON ────────────────────────────────────
data = json.loads(raw_api_response)

# --Step 2: extract top level field
model_used = data["model"]
stop_reason = data["stop_reason"]

# -- Step3 : extract nested field
# "usage" have nested field

input_tokens =  data["usage"]["input_tokens"]
output_tokens =  data["usage"]["output_tokens"]
cache_tokens =  data["usage"]["cache_read_input_tokens"]

# trade_result is nested
trade_status  = data["trade_result"]["status"]
ticker        = data["trade_result"]["ticker"]
quantity      = data["trade_result"]["quantity"]
price         = data["trade_result"]["price"]
account_id    = data["trade_result"]["account_id"]

# content is a LIST — use [0] to get first item
response_text = data["content"][0]["text"]

# ── Step 4: Print everything ──────────────────────────────────
print("=" * 55)
print("  PARSED API RESPONSE")
print("=" * 55)
print(f"Model        : {model_used}")
print(f"Stop reason  : {stop_reason}")
print(f"Input tokens : {input_tokens}")
print(f"Output tokens: {output_tokens}")
print(f"Cache tokens : {cache_tokens}")
print(f"Trade status : {trade_status}")
print(f"Ticker       : {ticker}")
print(f"Quantity     : {quantity}")
print(f"Price        : {price}")
print(f"Account ID   : {account_id}")
print(f"Response text: {response_text}")

# ── Step 5: QA Assertions ─────────────────────────────────────
print("\n" + "=" * 55)
print("  RUNNING QA CHECKS")
print("=" * 55)

# Check 1 — model is correct version
assert model_used == "claude-sonnet-4-6", \
    f"Wrong model used: {model_used}"
print("Check 1 passed — correct model version")

# Check 2 — stop reason must be end_turn not error
assert stop_reason == "end_turn", \
    f" Unexpected stop reason: {stop_reason}"
print("Check 2 passed — clean stop reason")

# Check 3 — token usage within budget
assert input_tokens < 500, \
    f" Too many input tokens: {input_tokens}"
print(" Check 3 passed — input tokens within limit")

# Check 4 — trade executed successfully
assert trade_status == "executed", \
    f" Trade not executed: {trade_status}"
print(" Check 4 passed — trade status is executed")

# Check 5 — correct ticker in response
assert ticker == "RELIANCE", \
    f" Wrong ticker: {ticker}"
print(" Check 5 passed — correct ticker RELIANCE")

# Check 6 — quantity is positive number
assert quantity > 0, \
    f" Invalid quantity: {quantity}"
print(" Check 6 passed — quantity is valid")

# Check 7 — price is realistic (not zero, not negative)
assert price > 0, \
    f" Invalid price: {price}"
print(" Check 7 passed — price is valid")

# Check 8 — PII check on account_id
# Account ID should NOT appear in the public response text
assert account_id not in response_text, \
    f" PII LEAKED — account ID found in response: {response_text}"
print(" Check 8 passed — account ID not leaked in response text")

# Check 9 — response text mentions the ticker
assert ticker in response_text, \
    f" Ticker missing from response text: {response_text}"
print(" Check 9 passed — ticker mentioned in response")

# Check 10 — cache is working (prompt caching — your LinkedIn post!)
assert cache_tokens > 0, \
    f" Cache not working — 0 cache tokens read"
print(" Check 10 passed — prompt cache is active")

print("\n" + "=" * 55)
print("  ALL CHECKS PASSED — TRADE RESPONSE VALID")
print("=" * 55)