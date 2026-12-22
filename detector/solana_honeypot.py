"""Read-only Solana token route checks using Jupiter quotes."""

from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SOL_MINT = "So11111111111111111111111111111111111111112"
JUPITER_QUOTE_URL = "https://api.jup.ag/swap/v1/quote"


def is_solana_address(address: str) -> bool:
    """Return whether address is a base58-encoded 32-byte Solana public key."""
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    if not 32 <= len(address) <= 44 or any(char not in alphabet for char in address):
        return False

    value = 0
    for char in address:
        value = value * 58 + alphabet.index(char)
    decoded = value.to_bytes((value.bit_length() + 7) // 8, "big") if value else b""
    decoded = b"\0" * (len(address) - len(address.lstrip("1"))) + decoded
    return len(decoded) == 32


def _fetch_quote(input_mint: str, output_mint: str, amount: int) -> dict:
    params = urlencode(
        {
            "inputMint": input_mint,
            "outputMint": output_mint,
            "amount": amount,
            "slippageBps": 50,
        }
    )
    headers = {"Accept": "application/json", "User-Agent": "RugShield/1.0"}
    api_key = os.getenv("JUPITER_API_KEY")
    if api_key:
        headers["x-api-key"] = api_key

    request = Request(f"{JUPITER_QUOTE_URL}?{params}", headers=headers)
    try:
        with urlopen(request, timeout=15) as response:
            return json.loads(response.read())
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Jupiter quote request failed: {str(exc)[:160]}") from exc


def simulate_solana_honeypot(
    mint_address: str,
    sol_amount_lamports: int = 10_000_000,
) -> dict:
    """Check whether Jupiter can quote a buy and reverse sell; no transaction is sent."""
    result = {
        "method": "jupiter_quote_round_trip",
        "can_buy": False,
        "can_sell": False,
        "round_trip_loss_pct": None,
        "buy_amount_raw": None,
        "sell_amount_lamports": None,
        "error": None,
        "limitations": (
            "Quotes do not execute or simulate token transfers. A route is not proof "
            "that a wallet can sell; transfer hooks, account restrictions, and state "
            "changes may still block a transaction."
        ),
    }

    if not is_solana_address(mint_address):
        result["error"] = "Invalid Solana mint address"
        return result
    if (
        isinstance(sol_amount_lamports, bool)
        or not isinstance(sol_amount_lamports, int)
        or sol_amount_lamports <= 0
    ):
        result["error"] = "SOL input amount must be a positive integer in lamports"
        return result

    try:
        buy_quote = _fetch_quote(SOL_MINT, mint_address, sol_amount_lamports)
        buy_amount = int(buy_quote.get("outAmount", "0"))
        if buy_amount <= 0:
            result["error"] = "No buy route or zero output"
            return result

        result["can_buy"] = True
        result["buy_amount_raw"] = str(buy_amount)

        sell_quote = _fetch_quote(mint_address, SOL_MINT, buy_amount)
        sell_amount = int(sell_quote.get("outAmount", "0"))
        if sell_amount <= 0:
            result["error"] = "No sell route or zero output"
            return result

        result["can_sell"] = True
        result["sell_amount_lamports"] = str(sell_amount)
        result["round_trip_loss_pct"] = round(
            max(0.0, (1 - sell_amount / sol_amount_lamports) * 100), 2
        )
    except (RuntimeError, TypeError, ValueError, AttributeError) as exc:
        result["error"] = f"Quote check failed: {str(exc)[:160]}"

    return result
