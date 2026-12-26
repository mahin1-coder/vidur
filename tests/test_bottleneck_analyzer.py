import unittest

from vidur.config_optimizer.analyzer.bottleneck_analyzer import BottleneckAnalyzer


class TestMemoryBottleneck(unittest.TestCase):
    def analyze(self, batch_cap=16, memory_percent=90, batch_sizes="[1, 2, 4, 8, 8]"):
        row = {
            "TTFT_95%": 1.8,
            "Batch Size": batch_cap,
            "batch_size_cdf": batch_sizes,
            "memory_usage_mean": memory_percent,
            "busy_time_percent_mean": 95,
        }
        return BottleneckAnalyzer(95, 2.0, 99, 200).analyze(row)

    def test_batch_percentile_is_relative_to_configured_cap(self):
        # The same P75 batch size of 8 uses 50%, 80%, or 100% of the cap.
        self.assertIn("Low memory availability", self.analyze(batch_cap=16))
        self.assertIn("Low prefill throughput", self.analyze(batch_cap=10))
        self.assertIn("Increase max batch size", self.analyze(batch_cap=8))

    def test_memory_usage_is_reported_in_percentage_points(self):
        for usage in (1, 50, 70):
            with self.subTest(usage=usage):
                self.assertIn(
                    "Low prefill throughput", self.analyze(memory_percent=usage)
                )

    def test_batch_at_seventy_percent_is_not_low(self):
        message = self.analyze(batch_cap=10, batch_sizes="[1, 2, 4, 7, 8]")
        self.assertIn("Low prefill throughput", message)
