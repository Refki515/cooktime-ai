import csv
import json
import logging
import math
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from .integrity import verify_entries
from .registry import CLASSES, MODEL_META

logger = logging.getLogger(__name__)
DATASET_ARCHIVE = "CookTime_Dataset_v1.0.zip"
RESEARCH_ARCHIVE = "CookTime_Final_Research_Results.zip"
DATASET_CONFIG = "research_config.json"
SPLIT_MANIFEST = "split_manifest.csv"
FINAL = "final_testing/"
STATISTICS = f"{FINAL}statistical_analysis/"
PROTOCOL = f"{FINAL}locked_protocol.json"
ENVIRONMENT = f"{FINAL}environment_info.json"
DATASET_NOTEBOOK = "Data Engineer Dataset.ipynb"
EXPERIMENT_NOTEBOOK = "CookTime_Experimental_Design.ipynb"
SUMMARY = f"{FINAL}final_test_summary.csv"
BASELINES = f"{FINAL}baseline_test_results.csv"
PER_SEED = f"{FINAL}final_metrics_per_seed.csv"
HELD_OUT = "held_out_test"
VALIDATION = "validation"
E1, E2, E3, E4, E5, E6 = SCENARIOS = (
    "E1_ingredient", "E2_instruction", "E3_combined", "E4_robustness",
    "E5_combined_masked", "E6_removal",
)
SEEDS = (42, 7, 123)
NEURAL = ("bilstm", "indobert")
MODELS = {
    "TF-IDF + LR": "tfidf_lr",
    "BiLSTM": "bilstm",
    "IndoBERT": "indobert",
    "Text Length + LR": "text_length_lr",
    "Majority Classifier": "majority_classifier",
}
METRICS = (
    ("accuracy", "Accuracy"), ("balanced_accuracy", "Balanced Accuracy"),
    ("macro_precision", "Macro Precision"), ("macro_recall", "Macro Recall"),
    ("macro_f1", "Macro F1"), ("weighted_f1", "Weighted F1"), ("qwk", "QWK"),
)
SCOPE_NAMES = {
    "Full Test": "all", "Full Validation": "all",
    "Affected Subset": "affected", "Affected": "affected",
    "Unaffected Subset": "unaffected", "Unaffected": "unaffected",
}
SAMPLE_COUNTS = {
    HELD_OUT: {"all": 203, "affected": 56, "unaffected": 147},
    VALIDATION: {"all": 206, "affected": 59},
}
CLASS_SUPPORT = (80, 96, 27)


class ResearchUnavailable(RuntimeError):
    pass


def _require(condition, description):
    if not condition:
        raise ValueError(description)


def _number(value, minimum=0, maximum=1):
    result = float(value)
    _require(math.isfinite(result) and minimum <= result <= maximum, "Invalid research number")
    return result


def _count(value):
    result = int(value)
    _require(result >= 0, "Invalid research count")
    return result


def _boolean(value):
    return {"True": True, "False": False}[value]


def _text(value):
    _require(isinstance(value, str) and bool(value.strip()), "Invalid research text")
    return value


def _identity(display_name):
    return {"model_id": MODELS[display_name], "display_name": display_name}


def _aggregation(model_id):
    return "three_seed_mean" if model_id in NEURAL else "single_run"


def _scenario(value):
    _require(value in SCENARIOS, "Unknown scenario")
    return value


def _coverage(actual, expected):
    actual = list(actual)
    expected = set(expected)
    _require(len(actual) == len(expected) and set(actual) == expected, "Invalid research row coverage")


def _scope_rows(rows, scope):
    return rows if scope is None else [row for row in rows if row["scope"] == scope]


def _fracs(*keys):
    return dict.fromkeys(keys, "fraction")


def _sample_count(split):
    return SAMPLE_COUNTS[split]["all"]


def _research_sources(*entries):
    return tuple(f"{RESEARCH_ARCHIVE} :: {entry}" for entry in entries)


def _dataset_sources(*entries):
    return tuple(f"{DATASET_ARCHIVE} :: {entry}" for entry in entries)


def _payload(data, sources, split, scope, count, aggregation, units):
    return {
        "meta": {
            "source": list(sources), "split": split, "scope": scope, "sample_count": count,
            "aggregation_method": aggregation, "metric_units": units,
        },
        "data": data,
    }


class ResearchData:
    def __init__(self, dataset_dir: Path, research_dir: Path):
        self._dataset_dir = dataset_dir
        self._research_dir = research_dir

    def get(self, section: str, split: str | None = None, scope: str | None = None) -> dict:
        fixed = {
            "overview": self._overview,
            "performance": self._performance,
            "per-class": self._per_class,
            "confusion-matrices": self._confusion_matrices,
            "bootstrap": self._bootstrap,
            "ordinal-errors": self._ordinal_errors,
            "efficiency": self._efficiency,
            "methodology": self._methodology,
        }
        if split is not None and (section not in {"ablation", "temporal"} or split not in SAMPLE_COUNTS):
            raise ValueError("Filter split tidak tersedia.")
        split = HELD_OUT if split is None else split
        if scope is not None:
            allowed = {
                "temporal": SAMPLE_COUNTS[split],
                "prediction-flips": ("affected", "unaffected"),
            }
            if scope not in allowed.get(section, ()):
                raise ValueError("Filter scope tidak tersedia.")
        if section not in fixed and section not in {"ablation", "temporal", "prediction-flips"}:
            raise ValueError("Bagian riset tidak tersedia.")

        try:
            if section == "ablation":
                return self._ablation(split)
            if section == "temporal":
                return self._temporal(split, scope)
            if section == "prediction-flips":
                return self._prediction_flips(scope)
            return fixed[section]()
        except (OSError, ValueError, LookupError, TypeError, csv.Error, OverflowError) as exc:
            logger.warning("Research section %s unavailable (%s)", section, type(exc).__name__)
            raise ResearchUnavailable("Data riset belum dapat ditampilkan.") from exc

    def _path(self, entry, dataset=False):
        if dataset:
            verify_entries(self._dataset_dir, (entry,))
            return self._dataset_dir / entry
        verify_entries(self._research_dir, (entry,), "report_checksums.json")
        return self._research_dir / entry

    def _csv(self, entry, columns, dataset=False):
        with self._path(entry, dataset).open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file, strict=True)
            _require(bool(reader.fieldnames) and set(columns) <= set(reader.fieldnames)
                     and len(set(reader.fieldnames)) == len(reader.fieldnames), "Missing or duplicate CSV fields")
            rows = list(reader)
            _require(bool(rows) and all(None not in row and None not in row.values() for row in rows),
                     "Invalid research CSV rows")
            return rows

    def _json(self, entry, dataset=False):
        result = json.loads(self._path(entry, dataset).read_text(encoding="utf-8-sig"))
        _require(isinstance(result, dict), "Invalid research JSON")
        return result

    def _overview(self):
        config = self._json(DATASET_CONFIG, dataset=True)
        rows = self._csv(SPLIT_MANIFEST, ("id", "recipe_group", "label", "has_masked_duration", "split"), True)
        splits = {"train": "train", "validation": VALIDATION, "test": HELD_OUT}
        _coverage((_count(row["id"]) for row in rows), range(config["source_dataset"]["records"]))
        labels = Counter()
        groups = {}
        split_rows = defaultdict(list)
        for row in rows:
            group = _count(row["recipe_group"])
            label = _count(row["label"])
            _require(label < len(CLASSES), "Unknown dataset class")
            labels[label] += 1
            split = splits[row["split"]]
            _require(groups.setdefault(group, split) == split, "Group crosses dataset splits")
            split_rows[split].append((group, _boolean(row["has_masked_duration"])))
        _require(tuple(labels[label] for label in range(len(CLASSES))) == (499, 741, 160)
                 and len(groups) == config["grouping"]["final_groups"] == 1213
                 and config["label_mapping"] == {name: i for i, name in enumerate(CLASSES)},
                 "Invalid dataset counts or classes")
        for name in CLASSES:
            _text(config["class_definition"][name])

        split_summary = []
        affected_counts = {"train": 291, "validation": 59, "test": 56}
        for original, split in splits.items():
            members = split_rows[split]
            affected_groups = [group for group, affected in members if affected]
            _require(len(members) == config["data_splitting"][f"{original}_size"]
                     and len(affected_groups) == affected_counts[original], "Invalid split counts")
            split_summary.append({
                "split": split, "recipe_count": len(members), "group_count": len({group for group, _ in members}),
                "affected_count": len(affected_groups), "affected_group_count": len(set(affected_groups)),
            })
        masking = config["temporal_masking"]
        _require(sum(row["affected_count"] for row in split_summary) == masking["masked_recipes"] == 406,
                 "Invalid masking count")
        data = {
            "dataset_version": _text(config["dataset_version"]), "total_recipes": len(rows),
            "total_groups": len(groups),
            "class_distribution": [
                {"class_id": class_id, "class_name": name, "count": labels[class_id]}
                for class_id, name in enumerate(CLASSES)
            ],
            "splits": split_summary,
            "temporal_masking": {
                "regex_version": _count(masking["regex_version"]), "mask_token": _text(masking["mask_token"]),
                "detected_candidates": _count(masking["detected_candidates"]),
                "masked_expressions": _count(masking["masked_expressions"]), "masked_recipes": masking["masked_recipes"],
                "annotation_method": _text(masking["annotation_method"]),
                "independent_validation": masking["independent_validation"] is True,
            },
        }
        units = dict.fromkeys(("total_recipes", "recipe_count", "affected_count", "masked_recipes"), "recipes")
        units.update(dict.fromkeys(("total_groups", "group_count", "affected_group_count"), "recipe_groups"))
        units.update({"count": "recipes", "detected_candidates": "expressions", "masked_expressions": "expressions"})
        return _payload(data, _dataset_sources(DATASET_CONFIG, SPLIT_MANIFEST), "dataset", None,
                        len(rows), "descriptive", units)

    def _performance(self):
        baseline_columns = tuple(label for _, label in METRICS)
        mean_columns = tuple(f"Mean_{label.replace(' ', '_')}" for label in baseline_columns)
        seed_rows = self._csv(PER_SEED, ("Model", "Scenario", "seed", "Samples"))
        _coverage(
            ((MODELS[row["Model"]], _scenario(row["Scenario"]), _count(row["seed"])) for row in seed_rows),
            product(NEURAL, SCENARIOS, SEEDS),
        )
        _require(all(_count(row["Samples"]) == _sample_count(HELD_OUT) for row in seed_rows),
                 "Invalid held-out denominator")
        means = self._csv(SUMMARY, ("Model", "Scenario", "Runs", "Std_Accuracy", "Std_Macro_F1", *mean_columns))
        _coverage(((MODELS[row["Model"]], _scenario(row["Scenario"])) for row in means), product(NEURAL, SCENARIOS))
        baselines = self._csv(BASELINES, ("Model", *baseline_columns))
        rows = []
        for row, columns in [(row, mean_columns) for row in means if row["Scenario"] == E3] + [
            (row, baseline_columns) for row in baselines
        ]:
            identity = _identity(row["Model"])
            aggregation = _aggregation(identity["model_id"])
            neural = aggregation == "three_seed_mean"
            runs = _count(row["Runs"]) if neural else 1
            _require(not neural or runs == len(SEEDS), "Invalid neural run count")
            metrics = {
                key: _number(row[column], -1 if key == "qwk" else 0)
                for (key, _), column in zip(METRICS, columns, strict=True)
            }
            rows.append({
                **identity, "scenario": E3, "aggregation_method": aggregation, "runs": runs,
                "seeds": list(SEEDS) if neural else [], "metrics": metrics,
                "std_accuracy": _number(row["Std_Accuracy"]) if neural else None,
                "std_macro_f1": _number(row["Std_Macro_F1"]) if neural else None,
            })
        _coverage((row["model_id"] for row in rows), MODELS.values())
        units = _fracs(*(key for key, _ in METRICS), "std_accuracy", "std_macro_f1")
        units.update({"qwk": "coefficient", "runs": "runs"})
        return _payload({"rows": rows}, _research_sources(SUMMARY, BASELINES, PER_SEED), HELD_OUT, "all",
                        _sample_count(HELD_OUT), "mixed", units)

    def _per_class(self):
        entry = f"{STATISTICS}per_class_summary.csv"
        columns = ("Model", "Scenario", "Class", "Mean_Precision", "Mean_Recall", "Mean_F1", "Std_F1", "Support")
        rows = []
        for row in self._csv(entry, columns):
            if _scenario(row["Scenario"]) != E3:
                continue
            identity = _identity(row["Model"])
            class_id = CLASSES.index(row["Class"])
            support = _count(row["Support"])
            aggregation = _aggregation(identity["model_id"])
            _require(support == CLASS_SUPPORT[class_id], "Invalid class denominator")
            _require((row["Std_F1"] != "") == (aggregation == "three_seed_mean"), "Invalid F1 uncertainty")
            rows.append({
                **identity, "scenario": E3, "class_id": class_id, "class_name": row["Class"],
                "precision": _number(row["Mean_Precision"]), "recall": _number(row["Mean_Recall"]),
                "f1": _number(row["Mean_F1"]), "std_f1": _number(row["Std_F1"]) if row["Std_F1"] else None,
                "support": support, "aggregation_method": aggregation,
            })
        _coverage(((row["model_id"], row["class_id"]) for row in rows), product(MODELS.values(), range(3)))
        units = {**_fracs("precision", "recall", "f1", "std_f1"), "support": "recipes"}
        return _payload({"rows": rows}, _research_sources(entry), HELD_OUT, "all", _sample_count(HELD_OUT),
                        "mixed", units)

    def _confusion_matrices(self):
        entry = f"{STATISTICS}confusion_matrix_analysis.csv"
        columns = ("Model", "Actual", "Predicted", "Mean_Count", "Proportion")
        cells = defaultdict(list)
        for row in self._csv(entry, columns):
            actual = CLASSES.index(row["Actual"])
            predicted = CLASSES.index(row["Predicted"])
            count = _number(row["Mean_Count"], maximum=CLASS_SUPPORT[actual])
            proportion = _number(row["Proportion"])
            _require(math.isclose(proportion, count / CLASS_SUPPORT[actual]), "Invalid matrix proportion")
            cells[row["Model"]].append({
                "actual_class_id": actual, "predicted_class_id": predicted, "count": count, "proportion": proportion,
            })
        _coverage((MODELS[name] for name in cells), ("tfidf_lr", *NEURAL))
        matrices = []
        for name, matrix in cells.items():
            _coverage(((cell["actual_class_id"], cell["predicted_class_id"]) for cell in matrix),
                      product(range(3), repeat=2))
            for class_id, support in enumerate(CLASS_SUPPORT):
                _require(math.isclose(sum(cell["count"] for cell in matrix if cell["actual_class_id"] == class_id),
                                      support), "Invalid matrix class total")
            identity = _identity(name)
            aggregation = _aggregation(identity["model_id"])
            matrices.append({
                **identity, "scenario": E3, "aggregation_method": aggregation,
                "count_kind": "mean_count" if aggregation == "three_seed_mean" else "count", "cells": matrix,
            })
        return _payload({"matrices": matrices}, _research_sources(entry), HELD_OUT, "all", _sample_count(HELD_OUT),
                        "mixed", {"count": "recipes", "proportion": "fraction"})

    def _ablation(self, split):
        entry = SUMMARY if split == HELD_OUT else "advanced_experiments/ablation_comparison.csv"
        columns = (
            "Model", "Scenario", "Runs", "Mean_Macro_F1", "Std_Macro_F1",
            "Mean_Accuracy", "Mean_Balanced_Accuracy", "Mean_QWK",
        )
        rows = []
        for row in self._csv(entry, columns):
            scenario = _scenario(row["Scenario"])
            if scenario not in (E1, E2, E3):
                continue
            runs = _count(row["Runs"])
            _require(runs == len(SEEDS), "Invalid ablation run count")
            rows.append({
                **_identity(row["Model"]), "scenario": scenario, "runs": runs,
                "mean_macro_f1": _number(row["Mean_Macro_F1"]), "std_macro_f1": _number(row["Std_Macro_F1"]),
                "mean_accuracy": _number(row["Mean_Accuracy"]),
                "mean_balanced_accuracy": _number(row["Mean_Balanced_Accuracy"]),
                "mean_qwk": _number(row["Mean_QWK"], -1),
            })
        _coverage(((row["model_id"], row["scenario"]) for row in rows), product(NEURAL, (E1, E2, E3)))
        units = _fracs("mean_macro_f1", "std_macro_f1", "mean_accuracy", "mean_balanced_accuracy")
        units.update({"mean_qwk": "coefficient", "runs": "runs"})
        return _payload({"rows": rows}, _research_sources(entry), split, "all", _sample_count(split),
                        "three_seed_mean", units)

    def _temporal(self, split, scope):
        held_out = split == HELD_OUT
        entry = f"{STATISTICS}temporal_subset_summary.csv" if held_out else "robustness_validation/robustness_summary.csv"
        counts = SAMPLE_COUNTS[split]
        columns = ("Model", "Scenario", "Scope", "Samples", "Mean_Accuracy", "Mean_Macro_F1", "Std_Macro_F1", "Mean_QWK")
        rows = []
        for row in self._csv(entry, columns if held_out else (*columns, "Runs")):
            row_scope = SCOPE_NAMES[row["Scope"]]
            count = _count(row["Samples"])
            runs = len(SEEDS) if held_out else _count(row["Runs"])
            _require(count == counts[row_scope] and runs == len(SEEDS), "Invalid temporal run or sample count")
            rows.append({
                **_identity(row["Model"]), "scenario": _scenario(row["Scenario"]), "scope": row_scope,
                "sample_count": count, "runs": runs, "mean_accuracy": _number(row["Mean_Accuracy"]),
                "mean_macro_f1": _number(row["Mean_Macro_F1"]), "std_macro_f1": _number(row["Std_Macro_F1"]),
                "mean_qwk": _number(row["Mean_QWK"], -1),
            })
        _coverage(((row["model_id"], row["scenario"], row["scope"]) for row in rows),
                  product(NEURAL, (E3, E4, E5, E6), counts))

        entries = [entry]
        deltas = []
        if held_out:
            delta_entry = f"{STATISTICS}temporal_differences.csv"
            entries.append(delta_entry)
            delta_columns = {scenario: f"{scenario}_minus_E3" for scenario in (E4, E5, E6)}
            mean_f1 = {(row["model_id"], row["scenario"], row["scope"]): row["mean_macro_f1"] for row in rows}
            for row in self._csv(delta_entry, ("Model", "Scope", *delta_columns.values())):
                identity = _identity(row["Model"])
                model = identity["model_id"]
                row_scope = SCOPE_NAMES[row["Scope"]]
                for scenario, column in delta_columns.items():
                    difference = _number(row[column], -1)
                    expected = mean_f1[model, scenario, row_scope] - mean_f1[model, E3, row_scope]
                    _require(math.isclose(difference, expected, abs_tol=1e-12), "Invalid temporal difference")
                    deltas.append({
                        **identity, "scope": row_scope, "scenario": scenario, "reference_scenario": E3,
                        "macro_f1_difference": difference,
                    })
            _coverage(((row["model_id"], row["scenario"], row["scope"]) for row in deltas),
                      product(NEURAL, (E4, E5, E6), counts))
        units = _fracs("mean_macro_f1", "std_macro_f1", "mean_accuracy")
        units.update({"mean_qwk": "coefficient", "sample_count": "recipes", "runs": "runs"})
        if held_out:
            units["macro_f1_difference"] = "fraction_difference"
        return _payload({"rows": _scope_rows(rows, scope), "deltas": _scope_rows(deltas, scope)},
                        _research_sources(*entries), split, scope, counts.get(scope), "three_seed_mean", units)

    def _prediction_flips(self, scope):
        entry = f"{STATISTICS}prediction_flip_summary.csv"
        count_columns = {
            "mean_changed": "Mean_Changed", "mean_correct_to_wrong": "Mean_Correct_to_Wrong",
            "mean_wrong_to_correct": "Mean_Wrong_to_Correct",
            "mean_wrong_to_different_wrong": "Mean_Wrong_to_Different_Wrong",
        }
        columns = ("Model", "Scenario", "Scope", "Samples", "Mean_Flip_Rate", *count_columns.values())
        rows = []
        for row in self._csv(entry, columns):
            row_scope = SCOPE_NAMES[row["Scope"]]
            count = _count(row["Samples"])
            means = {key: _number(row[column], maximum=count) for key, column in count_columns.items()}
            rate = _number(row["Mean_Flip_Rate"])
            changed = means["mean_changed"]
            _require(count == SAMPLE_COUNTS[HELD_OUT][row_scope] and math.isclose(rate, changed / count)
                     and math.isclose(changed, sum(value for key, value in means.items() if key != "mean_changed")),
                     "Invalid prediction flip counts")
            rows.append({
                **_identity(row["Model"]), "scenario": _scenario(row["Scenario"]), "scope": row_scope,
                "sample_count": count, "mean_flip_rate": rate, **means,
            })
        _coverage(((row["model_id"], row["scenario"], row["scope"]) for row in rows),
                  product(NEURAL, (E4, E6), ("affected", "unaffected")))
        units = dict.fromkeys(("sample_count", *count_columns), "recipes")
        units["mean_flip_rate"] = "fraction"
        return _payload({"rows": _scope_rows(rows, scope)}, _research_sources(entry), HELD_OUT, scope,
                        SAMPLE_COUNTS[HELD_OUT].get(scope), "three_seed_mean", units)

    def _bootstrap(self):
        entry = f"{STATISTICS}paired_group_bootstrap_results.csv"
        columns = (
            "RQ", "Scope", "Model_A", "Scenario_A", "Model_B", "Scenario_B", "Observed_Difference", "CI_95_Lower",
            "CI_95_Upper", "CI_Includes_Zero", "Recipe_Groups", "Missing_Class_Resamples", "Bootstrap_Iterations",
        )
        rows = []
        groups = {"all": 182, "affected": 52}
        for row in self._csv(entry, columns):
            scope = SCOPE_NAMES[row["Scope"]]
            rq = row["RQ"]
            observed = _number(row["Observed_Difference"], -1)
            lower = _number(row["CI_95_Lower"], -1)
            upper = _number(row["CI_95_Upper"], -1)
            includes_zero = _boolean(row["CI_Includes_Zero"])
            count = _count(row["Recipe_Groups"])
            iterations = _count(row["Bootstrap_Iterations"])
            missing = _count(row["Missing_Class_Resamples"])
            _require(rq in {"RQ1", "RQ1 Baseline", "RQ2", "RQ3"} and count == groups[scope]
                     and iterations == 2000 and missing <= iterations and lower <= upper
                     and includes_zero == (lower <= 0 <= upper), "Invalid bootstrap interval or denominator")
            rows.append({
                "rq": rq, "scope": scope, "model_a_id": MODELS[row["Model_A"]],
                "scenario_a": _scenario(row["Scenario_A"]), "model_b_id": MODELS[row["Model_B"]],
                "scenario_b": _scenario(row["Scenario_B"]), "observed_difference": observed,
                "ci_lower": lower, "ci_upper": upper, "ci_includes_zero": includes_zero,
                "recipe_groups": count, "missing_class_resamples": missing, "iterations": iterations,
                "confidence_level": 0.95,
            })
        key_fields = ("rq", "scope", "model_a_id", "scenario_a", "model_b_id", "scenario_b")
        _require(len(rows) == len({tuple(row[key] for key in key_fields) for row in rows}) == 19,
                 "Invalid bootstrap coverage")
        units = dict.fromkeys(("observed_difference", "ci_lower", "ci_upper"), "fraction_difference")
        units.update({
            "recipe_groups": "recipe_groups", "missing_class_resamples": "resamples",
            "iterations": "iterations", "confidence_level": "fraction",
        })
        return _payload({"rows": rows}, _research_sources(entry), HELD_OUT, None, None, "paired_group_bootstrap", units)

    def _ordinal_errors(self):
        entry = f"{STATISTICS}ordinal_error_summary.csv"
        proportions = {
            "correct_rate": "Correct_Rate", "adjacent_error_rate": "Adjacent_Error_Rate",
            "extreme_error_rate": "Extreme_Error_Rate", "underestimation_rate": "Underestimation_Rate",
            "overestimation_rate": "Overestimation_Rate",
        }
        rows = []
        for row in self._csv(entry, ("Model", "Ordinal_MAE", *proportions.values())):
            rates = {key: _number(row[column]) for key, column in proportions.items()}
            correct = rates["correct_rate"]
            adjacent = rates["adjacent_error_rate"]
            extreme = rates["extreme_error_rate"]
            mae = _number(row["Ordinal_MAE"], maximum=2)
            _require(math.isclose(correct + adjacent + extreme, 1)
                     and math.isclose(rates["underestimation_rate"] + rates["overestimation_rate"], adjacent + extreme)
                     and math.isclose(mae, adjacent + 2 * extreme), "Invalid ordinal error distribution")
            identity = _identity(row["Model"])
            rows.append({
                **identity, **rates, "ordinal_mae": mae, "aggregation_method": _aggregation(identity["model_id"]),
            })
        _coverage((row["model_id"] for row in rows), MODELS.values())
        return _payload({"rows": rows}, _research_sources(entry), HELD_OUT, "all", _sample_count(HELD_OUT),
                        "mixed", {**_fracs(*proportions), "ordinal_mae": "class_steps"})

    def _efficiency(self):
        neural_entry = f"{STATISTICS}computational_efficiency.csv"
        tfidf_entry = f"{STATISTICS}tfidf_efficiency.csv"
        timing_fields = {
            "mean_inference_seconds": "Mean_Inference_Seconds", "std_inference_seconds": "Std_Inference_Seconds",
            "milliseconds_per_recipe": "Milliseconds_Per_Recipe", "recipes_per_second": "Recipes_Per_Second",
        }
        columns = ("Model", "Device", "Hardware", "Batch_Size", *timing_fields.values())
        neural_columns = ("Seed", "Precision", "Parameters", "Parameter_Size_MiB")
        rows = []
        for is_neural, entry in ((True, neural_entry), (False, tfidf_entry)):
            for row in self._csv(entry, (*columns, *neural_columns) if is_neural else columns):
                identity = _identity(row["Model"])
                seed = _count(row["Seed"]) if is_neural else None
                parameters = _count(row["Parameters"]) if is_neural else None
                size = _number(row["Parameter_Size_MiB"], maximum=math.inf) if is_neural else None
                precision = _text(row["Precision"]) if is_neural else None
                _require((seed, parameters) == MODEL_META[identity["model_id"]][2:4], "Invalid benchmark model")
                rows.append({
                    **identity, "seed": seed, "device": _text(row["Device"]), "hardware": _text(row["Hardware"]),
                    "precision": precision, "batch_size": _count(row["Batch_Size"]), "parameters": parameters,
                    "parameter_size_mib": size,
                    **{key: _number(row[column], maximum=math.inf) for key, column in timing_fields.items()},
                })
        _coverage(((row["model_id"], row["batch_size"]) for row in rows), product(MODEL_META, (1, 8)))
        units = {
            "batch_size": "recipes", "parameters": "parameters", "parameter_size_mib": "MiB",
            "mean_inference_seconds": "seconds", "std_inference_seconds": "seconds",
            "milliseconds_per_recipe": "milliseconds_per_recipe", "recipes_per_second": "recipes_per_second",
        }
        return _payload({"rows": rows}, _research_sources(neural_entry, tfidf_entry), "benchmark", "all",
                        _sample_count(VALIDATION), None, units)

    def _methodology(self):
        overview = self._overview()
        dataset = overview["data"]
        config = self._json(DATASET_CONFIG, dataset=True)
        protocol = self._json(PROTOCOL)
        environment = self._json(ENVIRONMENT)
        _require(tuple(protocol["seeds"]) == tuple(environment["experiment_seeds"]) == SEEDS
                 and protocol["primary_comparison"] == E3 and protocol["test_set_reserved"] is True
                 and environment["test_samples"] == _sample_count(HELD_OUT), "Invalid locked protocol")
        dataset["class_definition"] = {name: _text(config["class_definition"][name]) for name in CLASSES}
        dataset["split_method"] = _text(config["data_splitting"]["method"])
        dataset["grouping_method"] = _text(config["grouping"]["method"])
        dataset["split_seed"] = _count(config["random_seed"])

        descriptions = (
            "Klasifikasi hanya dari bahan.", "Klasifikasi hanya dari instruksi.",
            "Klasifikasi dari bahan dan instruksi asli, dengan ekspresi durasi dipertahankan.",
            "Model yang dilatih pada E3 dievaluasi dengan ekspresi durasi diganti token [DURASI].",
            "Model dilatih dan dievaluasi pada bahan dan instruksi dengan ekspresi durasi diganti token [DURASI].",
            "Model yang dilatih pada E3 dievaluasi setelah ekspresi durasi dihapus dari input.",
        )
        scenarios = [
            {"id": scenario, "description": description, "input_field": _text(protocol["evaluation_scenarios"][scenario])}
            for scenario, description in zip(SCENARIOS, descriptions, strict=True)
        ]
        models = [
            {"model_id": model_id, "display_name": name, "architecture": architecture, "deployment_seed": seed,
             "parameters": parameters, "max_sequence_length": length}
            for model_id, (name, architecture, seed, parameters, length) in MODEL_META.items()
        ]
        _require(protocol["bilstm_max_length"] == MODEL_META["bilstm"][4]
                 and protocol["indobert_max_length"] == MODEL_META["indobert"][4], "Invalid model sequence limits")
        sources = (
            *overview["meta"]["source"], *_research_sources(PROTOCOL, ENVIRONMENT),
            DATASET_NOTEBOOK, EXPERIMENT_NOTEBOOK,
        )
        bootstrap = protocol["bootstrap_plan"]
        _require(bootstrap["iterations"] == environment["bootstrap_iterations"] == 2000
                 and bootstrap["confidence_level"] == 0.95, "Invalid bootstrap protocol")
        data = {
            "summary": "CookTime AI meneliti klasifikasi kategori durasi pada metadata resep Indonesia dari teks bahan "
                       "dan instruksi. Evaluasi utama menggunakan skenario E3 pada test set yang disisihkan sebelum evaluasi.",
            "research_questions": [
                {"id": "RQ1", "question": "Bagaimana kinerja BiLSTM, IndoBERT, dan baseline TF-IDF + LR pada input gabungan?"},
                {"id": "RQ2", "question": "Bagaimana hasil input gabungan dibandingkan dengan bahan atau instruksi saja?"},
                {"id": "RQ3", "question": "Bagaimana masking dan penghapusan ekspresi durasi memengaruhi kinerja model?"},
            ],
            "dataset": dataset,
            "preprocessing": [
                "Bahan dan instruksi dinormalisasi dengan Unicode NFKC. Empat karakter zero-width dihapus dan "
                "spasi dirapikan sebelum teks digabung.",
                "Format E3 adalah Bahan: {ingredient} Instruksi: {instruction}. Ekspresi durasi dipertahankan.",
                "BiLSTM memakai regex dan casefold dari eksperimen, vocabulary ekspor, serta batas 351 token. "
                "IndoBERT memakai tokenizer ekspor dengan batas 384 token. TF-IDF + LR memakai pipeline ekspor.",
            ],
            "models": models,
            "scenarios": scenarios,
            "evaluation_metrics": {
                "primary": _text(protocol["primary_metric"]),
                "additional": [_text(metric) for metric in config["evaluation_plan"]["additional_metrics"]],
                "experiment_seeds": list(SEEDS),
            },
            "bootstrap": {
                "method": _text(bootstrap["method"]), "iterations": bootstrap["iterations"],
                "confidence_level": bootstrap["confidence_level"], "random_seed": _count(bootstrap["random_seed"]),
                "difference": "Macro F1 model atau skenario A dikurangi B. Pengambilan ulang dilakukan per grup resep.",
            },
            "limitations": [
                "Target berasal dari metadata durasi resep. Durasi memasak aktual tidak diukur.",
                "Anotasi temporal ditinjau dengan bantuan AI. Verifikasi independen oleh manusia belum dilakukan.",
                "Generalisasi ke dataset eksternal dan kalibrasi probabilitas belum ditetapkan.",
                "Deteksi kemiripan resep bergantung pada ambang yang dipilih.",
                f"Benchmark neural memakai {_text(environment['hardware'])}. Benchmark TF-IDF memakai CPU x86_64, "
                "sehingga latensi antarperangkat perlu dibaca bersama perangkat, ukuran batch, dan presisi.",
            ],
            "references": [
                {"title": "Konfigurasi dataset", "source": sources[0]},
                {"title": "Manifest pembagian dataset", "source": sources[1]},
                {"title": "Protokol pengujian terkunci", "source": sources[2]},
                {"title": "Lingkungan eksperimen", "source": sources[3]},
                {"title": "Notebook persiapan dataset", "source": DATASET_NOTEBOOK},
                {"title": "Notebook desain eksperimen dan ekspor model", "source": EXPERIMENT_NOTEBOOK},
            ],
        }
        return _payload(data, sources, None, None, None, None, {"confidence_level": "fraction", "iterations": "iterations"})
