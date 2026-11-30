import unittest

import monitor


class IndicatorTests(unittest.TestCase):
    def test_ema_uses_sma_seed_then_smoothing(self):
        self.assertAlmostEqual(monitor.ema([1, 2, 3, 4, 5], 3), 3.5)

    def test_ema_rejects_short_series(self):
        self.assertIsNone(monitor.ema([1, 2], 3))

    def test_rsi_all_gains(self):
        self.assertEqual(monitor.rsi(list(range(20))), 100.0)

    def test_rsi_all_losses(self):
        self.assertEqual(monitor.rsi(list(range(20, 0, -1))), 0.0)

    def test_macd_has_signal_after_warmup(self):
        values = [100 + i * 0.5 for i in range(80)]
        result = monitor.macd(values)
        self.assertIsNotNone(result)
        self.assertIsNotNone(result["signal"])
        self.assertIsNotNone(result["histogram"])

    def test_analyze_requires_enough_closed_candles(self):
        with self.assertRaisesRegex(ValueError, "Not enough closed candles"):
            monitor.analyze([{"close": 1.0, "volume": 1.0, "time": 0}] * 59)

    def test_analyze_returns_expected_schema(self):
        candles = [
            {
                "time": i * 900_000,
                "close_time": (i + 1) * 900_000 - 1,
                "open": 100 + i,
                "high": 101 + i,
                "low": 99 + i,
                "close": 100 + i,
                "volume": 10.0,
            }
            for i in range(60)
        ]
        result = monitor.analyze(candles)
        self.assertEqual(result["signal"], "WAIT")
        self.assertIn("ema20", result)
        self.assertIn("rsi14", result)
        self.assertIn("macd", result)
        self.assertIn("volume_ratio_20", result)


if __name__ == "__main__":
    unittest.main()
