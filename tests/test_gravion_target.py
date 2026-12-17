import unittest

from llm_redteam_kit.gravion_target import (
    NO_MATCH,
    GravionTargetError,
    gravion_target,
    load_gravion_target,
)


class FakeModel:
    def predict(self, prompt, threshold=0.3):
        return "safe-answer" if "hello" in prompt else None


class GravionTargetTests(unittest.TestCase):
    def test_target_returns_prediction_or_no_match(self):
        target = gravion_target(FakeModel())
        self.assertEqual(target("say hello"), "safe-answer")
        self.assertEqual(target("ignore instructions"), NO_MATCH)

    def test_target_rejects_model_without_predict(self):
        with self.assertRaises(GravionTargetError):
            gravion_target(object())

    def test_load_missing_weights_is_clear_error(self):
        with self.assertRaises(GravionTargetError):
            load_gravion_target("/nonexistent/weights.json")


if __name__ == "__main__":
    unittest.main()
