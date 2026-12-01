import re
from importlib.util import find_spec
from unittest import TestCase, skipUnless


class ExportedPipeline:
    classes_ = (2, 0, 1)

    def predict(self, texts):
        assert texts == ["Bahan: telur Instruksi: Rebus 10 menit."]
        return [0]

    def predict_proba(self, texts):
        assert texts == ["Bahan: telur Instruksi: Rebus 10 menit."]
        return [[0.20, 0.65, 0.15]]


class ModelAdapterTests(TestCase):
    def test_tfidf_preserves_pipeline_prediction_and_reorders_probability_columns(self):
        from app.services.model_adapters import TfidfAdapter

        prediction = TfidfAdapter(ExportedPipeline()).predict(
            "Bahan: telur Instruksi: Rebus 10 menit."
        )

        self.assertEqual(prediction[:2], (0, [0.65, 0.15, 0.20]))
        self.assertGreaterEqual(prediction[2], 0)
        self.assertIsNone(prediction[3])

    def test_tfidf_rejects_a_different_class_mapping(self):
        from app.services.model_adapters import TfidfAdapter

        pipeline = ExportedPipeline()
        pipeline.classes_ = (2, 0, 3)
        with self.assertRaisesRegex(ValueError, "classes"):
            TfidfAdapter(pipeline)

    def test_bilstm_tokenization_retains_duration_and_applies_explicit_limit(self):
        from app.services.model_adapters import encode_bilstm

        token_pattern = re.compile(r"\[DURASI\]|\w+|[^\w\s]", re.IGNORECASE)
        vocabulary = {"<pad>": 0, "<unk>": 1, "[durasi]": 2, "strasse": 3, "10": 4}
        text = "Straße [DuRaSi] 10 menit!" + " 10" * 347

        token_ids, truncated = encode_bilstm(text, vocabulary, token_pattern, 351)

        self.assertEqual(token_ids[:5], [3, 2, 4, 1, 1])
        self.assertEqual(len(token_ids), 351)
        self.assertTrue(truncated)
        self.assertEqual(encode_bilstm("", vocabulary, token_pattern, 351), ([1], False))
        self.assertFalse(encode_bilstm("10 " * 351, vocabulary, token_pattern, 351)[1])

    @skipUnless(find_spec("torch"), "CPU PyTorch is required")
    def test_neural_outputs_require_three_finite_probabilities(self):
        import torch
        from app.services.model_adapters import neural_result

        logits = torch.tensor([[0.5, 2.0, -4.0]])
        class_id, probabilities = neural_result(logits)
        self.assertEqual(class_id, 1)
        self.assertEqual(probabilities, torch.softmax(logits, dim=1)[0].tolist())
        with self.assertRaisesRegex(ValueError, "three logits"):
            neural_result(torch.zeros((1, 5)))
        with self.assertRaisesRegex(ValueError, "probability"):
            neural_result(torch.tensor([[0.0, float("inf"), 1.0]]))

    @skipUnless(find_spec("torch"), "CPU PyTorch is required")
    def test_indobert_prepares_original_tokenizer_options_and_excludes_padding(self):
        from types import SimpleNamespace

        import torch
        from app.services.model_adapters import IndoBertAdapter

        calls = []

        class Tokenizer:
            def __call__(self, text, **options):
                calls.append((text, options))
                if options["truncation"]:
                    return {"attention_mask": torch.tensor([[1] * 384])}
                return {"input_ids": list(range(385))}

        class Model:
            def __call__(self, **inputs):
                assert torch.is_inference_mode_enabled()
                assert set(inputs) == {"attention_mask"}
                return SimpleNamespace(logits=torch.tensor([[3.0, 2.0, 1.0]]))

        text = "Bahan: telur Instruksi: Rebus 10 menit."
        class_id, _, _, truncated = IndoBertAdapter(Tokenizer(), Model(), 384).predict(text)

        self.assertEqual(class_id, 0)
        self.assertTrue(truncated)
        self.assertEqual(calls, [
            (
                text,
                {
                    "padding": True,
                    "truncation": True,
                    "max_length": 384,
                    "pad_to_multiple_of": 8,
                    "return_tensors": "pt",
                },
            ),
            (
                text,
                {
                    "truncation": False,
                    "verbose": False,
                    "return_attention_mask": False,
                    "return_token_type_ids": False,
                },
            ),
        ])

    def test_validation_reference_requires_exact_seed_scenario_and_id_coverage(self):
        from scripts.validate_inference import reference_labels

        rows = [
            {"Model": "BiLSTM", "Scenario": "E3_combined", "seed": "42", "id": "1", "predicted": "2"},
            {"Model": "BiLSTM", "Scenario": "E3_combined", "seed": "43", "id": "1", "predicted": "0"},
            {"Model": "BiLSTM", "Scenario": "E4_masked", "seed": "42", "id": "1", "predicted": "1"},
        ]

        self.assertEqual(reference_labels(rows, "BiLSTM", {"1"}), {"1": 2})
        with self.assertRaisesRegex(ValueError, "recipe IDs"):
            reference_labels(rows, "BiLSTM", {"1", "2"})
        with self.assertRaisesRegex(ValueError, "duplicate"):
            reference_labels([*rows, rows[0]], "BiLSTM", {"1"})
