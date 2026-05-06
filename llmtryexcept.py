import requests
import json
import logging

# ─── logging ───────────────────────────────
logging.basicConfig(level=logging.INFO)


def validate_kite_api_response(symbol: str) -> dict:
    """
    validation for Zerodha Kite API stock price endpoint.
    Handles common failure scenarios.
    """

    url = f"https://api.kite.trade/quote?i=NSE:{symbol}"
    headers = {
        "Authorization": "token api_key:access_token"  # replace with real values
    }

    try:
        # ── RISK 1: Network failure / API unreachable ──────
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()

        # ── RISK 2: Invalid JSON ───────────
        data = response.json()

        # ── RISK 3: Schema validation ─────────
        price = data["data"][f"NSE:{symbol}"]["last_price"]

        # ── RISK 4: Data validation ──────
        if not isinstance(price, (int, float)) or price <= 0:
            raise ValueError(f"Invalid price value: {price}")

        logging.info(f"✅ {symbol}: ₹{price:.2f} — PASS")
        return {"status": "PASS", "symbol": symbol, "price": price}

    except requests.exceptions.Timeout:
        logging.error(f"❌ {symbol}: API timed out after 5s")
        return {"status": "FAIL", "error": "TimeoutError", "symbol": symbol}

    except requests.exceptions.HTTPError as e:
        logging.error(f"❌ {symbol}: HTTP {e.response.status_code}")
        return {
            "status": "FAIL",
            "error": f"HTTPError {e.response.status_code}",
            "symbol": symbol,
        }

    except requests.exceptions.ConnectionError:
        logging.error(f"❌ {symbol}: Cannot reach Kite API")
        return {"status": "FAIL", "error": "ConnectionError", "symbol": symbol}

    except json.JSONDecodeError:
        logging.error(f"❌ {symbol}: Response is not valid JSON")
        return {"status": "FAIL", "error": "JSONDecodeError", "symbol": symbol}

    except KeyError as e:
        logging.error(f"❌ {symbol}: Schema changed — missing key {e}")
        return {"status": "FAIL", "error": f"KeyError: {e}", "symbol": symbol}

    except ValueError as e:
        logging.error(f"❌ {symbol}: Data quality issue — {e}")
        return {"status": "FAIL", "error": str(e), "symbol": symbol}

    finally:
        logging.info(f"validate_kite_api_response({symbol}) completed")


# ── Run test suite ───────────────────────────────────
symbols = ["INFY", "TCS", "RELIANCE"]

results = [validate_kite_api_response(s) for s in symbols]

print("\nFinal Results:")
for r in results:
    print(r)