import argparse
import csv
import io
import json
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

MODEL_IDS = {
    "TF-IDF + LR": "tfidf_lr", "Text Length + LR": "text_length_lr",
    "Majority Classifier": "majority_classifier", "BiLSTM": "bilstm", "IndoBERT": "indobert",
}
METRICS = ("Accuracy", "Balanced Accuracy", "Macro Precision", "Macro Recall",
           "Macro F1", "Weighted F1", "QWK")
STATS = "final_testing/statistical_analysis/"
CLASSES = {"Fast": 0, "Medium": 1, "Slow": 2}
SCOPES = {"Full Test": "all", "Full Validation": "all", "Affected": "affected",
          "Affected Subset": "affected", "Unaffected": "unaffected", "Unaffected Subset": "unaffected"}


def csv_rows(archive, name):
    with archive.open(name) as stream, io.TextIOWrapper(stream, encoding="utf-8-sig") as text:
        return list(csv.DictReader(text))


def compare_values(raw_rows, public_rows, raw_key, public_key, fields):
    mapped = {raw_key(row): row for row in raw_rows}
    for row in public_rows:
        original = mapped[public_key(row)]
        for wire, source in fields.items():
            expected = float(original[source]) if original[source] else None
            assert row[wire] == expected, (public_key(row), wire)
    return len(public_rows) * len(fields)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--base", default="http://127.0.0.1:8000")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    def research(section):
        with urlopen(f"{args.base}/api/v1/research/{section}", timeout=15) as response:
            return json.load(response)

    overview = research("overview")["data"]
    perf = research("performance")
    bootstrap = research("bootstrap")["data"]["rows"]
    with ZipFile(args.source / "CookTime_Dataset_v1.0.zip") as dataset:
        split_source = csv_rows(dataset, "split_manifest.csv")
    assert overview["total_recipes"] == len(split_source) == 1400
    assert [row["count"] for row in overview["class_distribution"]] == [
        sum(int(record["label"]) == category for record in split_source) for category in range(3)
    ]
    for name, count in (("train", 991), ("validation", 206), ("test", 203)):
        records = [row for row in split_source if row["split"] == name]
        assert len(records) == count
        public_split = next(row for row in overview["splits"] if row["split"] in {name, "held_out_test"} and (
            row["split"] != "held_out_test" or name == "test"
        ))
        assert public_split["recipe_count"] == count
        if name == "test":
            assert public_split["group_count"] == len({row["recipe_group"] for row in records}) == 182
            assert public_split["affected_count"] == sum(
                row["has_masked_duration"].lower() == "true" for row in records
            ) == 56

    rows = {row["model_id"]: row for row in perf["data"]["rows"]}
    assert set(rows) == set(MODEL_IDS.values())
    comparisons = 0
    checks = {}
    with ZipFile(args.source / "CookTime_Final_Research_Results.zip") as archive:
        baselines = csv_rows(archive, "final_testing/baseline_test_results.csv")
        neural = csv_rows(archive, "final_testing/final_test_summary.csv")
        for record in (*baselines, *(r for r in neural if r["Scenario"] == "E3_combined")):
            response = rows[MODEL_IDS[record["Model"]]]
            direct = record in baselines
            for metric in METRICS:
                public_name = metric.replace(" ", "_").lower()
                source_name = metric if direct else "Mean_" + metric.replace(" ", "_")
                assert response["metrics"][public_name] == float(record[source_name]), (record["Model"], metric)
                comparisons += 1
            if direct:
                assert response["std_macro_f1"] is None and response["std_accuracy"] is None
            else:
                assert response["seeds"] == [42, 7, 123]
        source_ci = csv_rows(archive, "final_testing/statistical_analysis/paired_group_bootstrap_results.csv")
        assert len(source_ci) == len(bootstrap) == 19
        for raw, public in zip(source_ci, bootstrap, strict=True):
            for source, wire in (("Observed_Difference", "observed_difference"),
                                 ("CI_95_Lower", "ci_lower"), ("CI_95_Upper", "ci_upper")):
                assert float(raw[source]) == public[wire]
            assert public["ci_lower"] <= 0 <= public["ci_upper"]
            assert public["iterations"] == int(raw["Bootstrap_Iterations"]) == 2000
        f1_stats = {"mean_macro_f1": "Mean_Macro_F1", "std_macro_f1": "Std_Macro_F1",
                    "mean_accuracy": "Mean_Accuracy"}

        def audit(section, entry, raw_key, public_key, fields, query=""):
            checks[section + query] = compare_values(
                csv_rows(archive, entry), research(section + query)["data"]["rows"],
                raw_key, public_key, fields,
            )

        def scenario_raw(row):
            return MODEL_IDS[row["Model"]], row["Scenario"]

        def scenario_wire(row):
            return row["model_id"], row["scenario"]

        def scope_raw(row):
            return *scenario_raw(row), SCOPES[row["Scope"]]

        def scope_wire(row):
            return *scenario_wire(row), row["scope"]

        audit(
            "per-class", STATS + "per_class_summary.csv",
            lambda r: (*scenario_raw(r), r["Class"]),
            lambda r: (*scenario_wire(r), r["class_name"]),
            {"precision": "Mean_Precision", "recall": "Mean_Recall", "f1": "Mean_F1",
             "std_f1": "Std_F1", "support": "Support"},
        )
        matrices = research("confusion-matrices")["data"]["matrices"]
        cells = [{**cell, "model_id": matrix["model_id"]} for matrix in matrices for cell in matrix["cells"]]
        checks["confusion-matrices"] = compare_values(
            csv_rows(archive, STATS + "confusion_matrix_analysis.csv"), cells,
            lambda r: (MODEL_IDS[r["Model"]], CLASSES[r["Actual"]], CLASSES[r["Predicted"]]),
            lambda r: (r["model_id"], r["actual_class_id"], r["predicted_class_id"]),
            {"count": "Mean_Count", "proportion": "Proportion"},
        )
        for entry, query in (("final_testing/final_test_summary.csv", ""),
                             ("advanced_experiments/ablation_comparison.csv", "?split=validation")):
            audit("ablation", entry, scenario_raw, scenario_wire, f1_stats, query)
        for entry, query in ((STATS + "temporal_subset_summary.csv", ""),
                             ("robustness_validation/robustness_summary.csv", "?split=validation")):
            audit("temporal", entry, scope_raw, scope_wire, {**f1_stats, "sample_count": "Samples"}, query)
        audit("prediction-flips", STATS + "prediction_flip_summary.csv", scope_raw, scope_wire,
              {"mean_changed": "Mean_Changed", "mean_flip_rate": "Mean_Flip_Rate", "sample_count": "Samples"})
        audit("ordinal-errors", STATS + "ordinal_error_summary.csv",
              lambda r: MODEL_IDS[r["Model"]], lambda r: r["model_id"],
              {"correct_rate": "Correct_Rate", "adjacent_error_rate": "Adjacent_Error_Rate",
               "extreme_error_rate": "Extreme_Error_Rate", "ordinal_mae": "Ordinal_MAE"})
        checks["efficiency"] = compare_values(
            csv_rows(archive, STATS + "computational_efficiency.csv")
            + csv_rows(archive, STATS + "tfidf_efficiency.csv"),
            research("efficiency")["data"]["rows"],
            lambda r: (MODEL_IDS[r["Model"]], int(r["Batch_Size"])),
            lambda r: (r["model_id"], r["batch_size"]),
            {"milliseconds_per_recipe": "Milliseconds_Per_Recipe", "recipes_per_second": "Recipes_Per_Second"},
        )
    result = {"dataset_recipes": 1400, "performance_values_matched": comparisons,
              "bootstrap_intervals_matched": len(bootstrap), "bootstrap_iterations": 2000,
              "held_out_recipes": 203, "held_out_groups": 182, "held_out_affected_recipes": 56,
              "additional_values_matched": checks}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
