import hashlib
import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class ResearchValidationTests(unittest.TestCase):
    def setUp(self):
        from app.services.research import ResearchData

        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.service = ResearchData(self.root / "dataset", self.root / "research")

    def test_invalid_filters_are_rejected_before_reading_files(self):
        for section, split, scope in (
            ("temporal", "validation", "unaffected"),
            ("temporal", "", None),
            ("prediction-flips", None, "all"),
            ("overview", "validation", None),
            ("ablation", None, "all"),
        ):
            with self.subTest(section=section, split=split, scope=scope):
                with self.assertRaises(ValueError):
                    self.service.get(section, split, scope)

    def test_known_section_reports_missing_file(self):
        from app.services.research import ResearchUnavailable

        with self.assertRaises(ResearchUnavailable):
            self.service.get("overview")

    def test_unusable_research_csv_fails_without_partial_data(self):
        from app.services.research import ResearchUnavailable

        research = self.root / "research"
        name = "final_testing/statistical_analysis/ordinal_error_summary.csv"
        entry = research / name
        entry.parent.mkdir(parents=True)
        entry.write_text(
            "Model,Correct_Rate,Adjacent_Error_Rate,Extreme_Error_Rate,Ordinal_MAE,"
            "Underestimation_Rate,Overestimation_Rate\nBiLSTM,NaN,0.5,0,0.5,0.5,0\n",
            encoding="utf-8",
        )
        checksum = hashlib.sha256(entry.read_bytes()).hexdigest()
        (research / "report_checksums.json").write_text(json.dumps({name: checksum}), encoding="utf-8")
        with self.assertRaises(ResearchUnavailable):
            self.service.get("ordinal-errors")


class RealResearchDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.services.research import ResearchData

        artifacts = Path(__file__).resolve().parents[2] / "artifacts"
        dataset = Path(os.environ.get("COOKTIME_TEST_DATASET_DIR", artifacts / "dataset"))
        research = Path(os.environ.get("COOKTIME_TEST_RESEARCH_DIR", artifacts / "research"))
        if not dataset.exists() or not research.exists():
            raise unittest.SkipTest("Local dataset and research archives have not been prepared")
        cls.service = ResearchData(dataset, research)

    def test_sections_serialize_aggregate_payloads_with_provenance(self):
        for section, split, scope, count, field, rows in (
            ("overview", "dataset", None, 1400, "splits", 3),
            ("performance", "held_out_test", "all", 203, "rows", 5),
            ("per-class", "held_out_test", "all", 203, "rows", 15),
            ("confusion-matrices", "held_out_test", "all", 203, "matrices", 3),
            ("ablation", "held_out_test", "all", 203, "rows", 6),
            ("temporal", "held_out_test", None, None, "rows", 24),
            ("prediction-flips", "held_out_test", None, None, "rows", 8),
            ("bootstrap", "held_out_test", None, None, "rows", 19),
            ("ordinal-errors", "held_out_test", "all", 203, "rows", 5),
            ("efficiency", "benchmark", "all", 206, "rows", 6),
            ("methodology", None, None, None, "scenarios", 6),
        ):
            with self.subTest(section=section):
                payload = self.service.get(section)
                self.assertEqual(set(payload), {"meta", "data"})
                meta = payload["meta"]
                self.assertEqual((meta["split"], meta["scope"], meta["sample_count"]), (split, scope, count))
                self.assertEqual(len(payload["data"][field]), rows)
                self.assertTrue(meta["source"])
                self.assertTrue(all("\\" not in source for source in meta["source"]))
                serialized = json.dumps(payload, allow_nan=False)
                for private_key in ("recipe_group", "recipe_id", "recipe_title", "ingredients", "instructions"):
                    self.assertNotIn(f'"{private_key}":', serialized)
                public_data = {key: value for key, value in payload["data"].items() if key != "references"}
                self.assertNotIn('"title":', json.dumps(public_data))

    def test_overview_counts_groups_separately_from_recipes(self):
        overview = self.service.get("overview")["data"]
        self.assertEqual(overview["total_groups"], 1213)
        self.assertEqual([row["count"] for row in overview["class_distribution"]], [499, 741, 160])
        self.assertIn(
            {"split": "held_out_test", "recipe_count": 203, "group_count": 182,
             "affected_count": 56, "affected_group_count": 52},
            overview["splits"],
        )

    def test_performance_distinguishes_seed_means_from_baselines(self):
        payload = self.service.get("performance")
        rows = {row["model_id"]: row for row in payload["data"]["rows"]}
        self.assertEqual(rows["tfidf_lr"]["metrics"]["macro_f1"], 0.536574544982362)
        self.assertIsNone(rows["tfidf_lr"]["std_macro_f1"])
        self.assertEqual(rows["bilstm"]["seeds"], [42, 7, 123])
        self.assertEqual(payload["meta"]["aggregation_method"], "mixed")

    def test_ablation_selects_the_correct_archive_entry_by_split(self):
        held_out = self.service.get("ablation")
        validation = self.service.get("ablation", "validation")
        self.assertIn("final_testing/final_test_summary.csv", held_out["meta"]["source"][0])
        self.assertIn("advanced_experiments/ablation_comparison.csv", validation["meta"]["source"][0])
        self.assertEqual(validation["meta"]["sample_count"], 206)
        self.assertEqual(len(validation["data"]["rows"]), 6)

    def test_temporal_respects_scope_and_only_held_out_has_deltas(self):
        validation = self.service.get("temporal", "validation", "affected")
        self.assertEqual(validation["meta"]["scope"], "affected")
        self.assertEqual(validation["meta"]["sample_count"], 59)
        self.assertEqual(len(validation["data"]["rows"]), 8)
        self.assertEqual(validation["data"]["deltas"], [])
        held_out = self.service.get("temporal", scope="unaffected")
        self.assertEqual(held_out["meta"]["sample_count"], 147)
        self.assertEqual(len(held_out["data"]["deltas"]), 6)
        self.assertTrue(all(row["scope"] == "unaffected" for row in held_out["data"]["deltas"]))

    def test_bootstrap_preserves_signed_differences_and_intervals(self):
        rows = self.service.get("bootstrap")["data"]["rows"]
        row = next(row for row in rows if row["rq"] == "RQ1")
        self.assertEqual((row["model_a_id"], row["model_b_id"]), ("bilstm", "indobert"))
        self.assertEqual(row["observed_difference"], 0.010302495622689312)
        self.assertEqual(row["ci_lower"], -0.049567333839152614)
        self.assertEqual(row["ci_upper"], 0.07066883591744887)
        self.assertTrue(all(row["ci_includes_zero"] for row in rows))
        self.assertEqual({row["recipe_groups"] for row in rows}, {182, 52})

    def test_efficiency_keeps_hardware_context_and_optional_fields(self):
        rows = self.service.get("efficiency")["data"]["rows"]
        self.assertEqual({row["hardware"] for row in rows}, {"Tesla T4", "x86_64"})
        tfidf = next(row for row in rows if row["model_id"] == "tfidf_lr")
        self.assertIsNone(tfidf["precision"])
        self.assertIsNone(tfidf["seed"])
        self.assertIsNone(tfidf["parameters"])
        self.assertTrue(all(row["seed"] == 42 for row in rows if row["model_id"] != "tfidf_lr"))
