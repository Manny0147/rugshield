import unittest
from unittest.mock import patch

from detector.solana_honeypot import is_solana_address, simulate_solana_honeypot


MINT = "So11111111111111111111111111111111111111112"


class SolanaHoneypotTests(unittest.TestCase):
    def test_validates_solana_public_key_length(self):
        self.assertTrue(is_solana_address(MINT))
        self.assertFalse(is_solana_address("not-a-mint"))
        self.assertFalse(is_solana_address("111"))

    @patch("detector.solana_honeypot._fetch_quote")
    def test_quotes_buy_and_sell_and_calculates_round_trip_loss(self, fetch_quote):
        fetch_quote.side_effect = [
            {"outAmount": "200"},
            {"outAmount": "9000000"},
        ]

        result = simulate_solana_honeypot(MINT, 10_000_000)

        self.assertTrue(result["can_buy"])
        self.assertTrue(result["can_sell"])
        self.assertEqual(result["round_trip_loss_pct"], 10.0)
        self.assertEqual(fetch_quote.call_count, 2)

    @patch("detector.solana_honeypot._fetch_quote")
    def test_reports_buy_route_without_sell_route(self, fetch_quote):
        fetch_quote.side_effect = [{"outAmount": "200"}, {"outAmount": "0"}]

        result = simulate_solana_honeypot(MINT, 10_000_000)

        self.assertTrue(result["can_buy"])
        self.assertFalse(result["can_sell"])
        self.assertIsNone(result["round_trip_loss_pct"])
        self.assertEqual(result["error"], "No sell route or zero output")

    @patch("detector.solana_honeypot._fetch_quote")
    def test_does_not_request_quote_for_invalid_mint(self, fetch_quote):
        result = simulate_solana_honeypot("invalid")

        self.assertFalse(result["can_buy"])
        self.assertEqual(result["error"], "Invalid Solana mint address")
        fetch_quote.assert_not_called()

    @patch("detector.solana_honeypot._fetch_quote")
    def test_rejects_non_positive_lamports(self, fetch_quote):
        result = simulate_solana_honeypot(MINT, 0)

        self.assertEqual(
            result["error"], "SOL input amount must be a positive integer in lamports"
        )
        fetch_quote.assert_not_called()


if __name__ == "__main__":
    unittest.main()
