import pytest

from load_scores import load_scores


def write_csv(tmp_path, content, encoding="utf-8"):
    path = tmp_path / "test_scores.csv"
    path.write_text(content, encoding=encoding)
    return path


def test_valid_rows_and_duplicate_names(tmp_path):
    path = write_csv(tmp_path, "name,score\n김하나,88\n김하나,91\n")

    kept, skipped = load_scores(path)

    assert kept == [("김하나", 88), ("김하나", 91)]
    assert skipped == []


def test_strips_whitespace_and_accepts_comma_in_name(tmp_path):
    path = write_csv(tmp_path, 'name,score\n" 박세리, 주니어 ", 95 \n')

    kept, skipped = load_scores(path)

    assert kept == [("박세리, 주니어", 95)]
    assert skipped == []


def test_blank_lines_are_ignored_and_line_numbers_are_preserved(tmp_path):
    path = write_csv(tmp_path, "name,score\n\n이름,결석\n\n다른이름,101\n")

    kept, skipped = load_scores(path)

    assert kept == []
    assert skipped == [
        (3, "이름,결석", "점수가 정수가 아님"),
        (5, "다른이름,101", "점수가 0~100 밖"),
    ]


def test_reads_utf8_bom(tmp_path):
    path = write_csv(
        tmp_path,
        "name,score\n김하나,88\n",
        encoding="utf-8-sig",
    )

    assert load_scores(path) == ([("김하나", 88)], [])


@pytest.mark.parametrize("content", ["", "name,score\n"])
def test_empty_file_or_header_only_returns_empty_results(tmp_path, content):
    path = write_csv(tmp_path, content)

    assert load_scores(path) == ([], [])


def test_missing_file_raises_file_not_found_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_scores(tmp_path / "missing.csv")


@pytest.mark.parametrize(
    ("score", "is_valid"),
    [
        (-1, False),
        (0, True),
        (1, True),
        (99, True),
        (100, True),
        (101, False),
    ],
)
def test_score_boundaries(tmp_path, score, is_valid):
    path = write_csv(tmp_path, f"name,score\n최경계,{score}\n")

    kept, skipped = load_scores(path)

    if is_valid:
        assert kept == [("최경계", score)]
        assert skipped == []
    else:
        assert kept == []
        assert skipped == [(2, f"최경계,{score}", "점수가 0~100 밖")]


@pytest.mark.parametrize(
    ("row", "reason"),
    [
        ("한칸만", "열 개수가 2가 아님"),
        ("이름,80,추가", "열 개수가 2가 아님"),
        (",90", "이름이 비어 있음"),
        ("이름,", "점수가 비어 있음"),
        ("이름,결석", "점수가 정수가 아님"),
        ("이름,88.5", "점수가 정수가 아님"),
    ],
)
def test_invalid_rows_are_recorded(tmp_path, row, reason):
    path = write_csv(tmp_path, f"name,score\n{row}\n")

    kept, skipped = load_scores(path)

    assert kept == []
    assert skipped == [(2, row, reason)]