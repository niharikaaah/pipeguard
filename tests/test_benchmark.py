from engine.benchmark import run_benchmark


def test_authored_rule_benchmark_passes_all_cases():
    result = run_benchmark()
    assert result["case_count"] == 6
    assert result["passed_cases"] == 6
    assert result["precision"] == 100.0
    assert result["recall"] == 100.0
    assert result["f1"] == 100.0
    assert result["exact_match_rate"] == 100.0


def test_benchmark_explicitly_disclaims_field_validation():
    result = run_benchmark()
    assert "not independent or field validation" in result["scope"]
