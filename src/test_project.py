import os
import pandas as pd
import networkx as nx

from classify_bloom import classify_question


def test_data_file_exists():
    assert os.path.exists(
        "data/stackoverflow_python.csv"
    )


def test_required_columns():
    df = pd.read_csv(
        "data/stackoverflow_python.csv"
    )

    required = [
        "question_id",
        "asker_id",
        "answerer_id",
        "question_title",
        "question_body"
    ]

    for column in required:
        assert column in df.columns


def test_network_direction():
    graph = nx.DiGraph()

    answerer = 1
    asker = 2

    graph.add_edge(answerer, asker)

    assert graph.has_edge(1, 2)
    assert not graph.has_edge(2, 1)


def test_bloom_classification():
    level, verb = classify_question(
        "How do I implement a Python function?",
        ""
    )

    assert level == "Applying"
    assert verb == "implement"


def test_bloom_output():
    df = pd.read_csv(
        "data/stackoverflow_python_bloom.csv"
    )

    valid_levels = {
        "Remembering",
        "Understanding",
        "Applying",
        "Analyzing",
        "Evaluating",
        "Creating"
    }

    assert df["bloom_level"].isin(
        valid_levels
    ).all()


def main():
    tests = [
        test_data_file_exists,
        test_required_columns,
        test_network_direction,
        test_bloom_classification,
        test_bloom_output
    ]

    passed = 0

    for test in tests:
        try:
            test()
            print(f"PASS: {test.__name__}")
            passed += 1

        except AssertionError:
            print(f"FAIL: {test.__name__}")

    print(
        f"\n{passed}/{len(tests)} tests passed"
    )


if __name__ == "__main__":
    main()