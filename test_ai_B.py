from pathlib import Path
import pytest

# 실제 구현된 모듈 경로에 맞게 수정하세요.
# 예: from scores_loader import load_scores
from your_module import load_scores


def _write_csv(tmp_path: Path, filename: str, content: str) -> Path:
    file_path = tmp_path / filename
    file_path.write_text(content.lstrip("\n"), encoding="utf-8")
    return file_path


def _extract_scores(result) -> list[tuple[str, int]]:
    """
    명세서상 반환 형태가 (이름, 점수) 리스트인 경우와
    (결과 리스트, 스킵/리포트 정보) 튜플인 경우 모두에 대응하기 위한 헬퍼입니다.
    """
    if isinstance(result, tuple) and len(result) == 2 and isinstance(result[0], list):
        return result[0]
    return result


# ---------------------------------------------------------------------------
# 1. 정상 케이스 (Normal)
# ---------------------------------------------------------------------------

def test_normal_csv_parsing(tmp_path: Path):
    csv_path = _write_csv(
        tmp_path,
        "normal.csv",
        """
        name,score
        Alice,85
        Bob,92
        """,
    )

    result = load_scores(csv_path)
    assert _extract_scores(result) == [("Alice", 85), ("Bob", 92)]


def test_quoted_name_with_comma_and_quotes(tmp_path: Path):
    csv_path = _write_csv(
        tmp_path,
        "quoted.csv",
        """
        name,score
        "Kim, Minji",88
        "Lee ""Ace"" Jun",75
        """,
    )

    result = load_scores(csv_path)
    assert _extract_scores(result) == [("Kim, Minji", 88), ('Lee "Ace" Jun', 75)]


def test_duplicate_names_are_accumulated_not_overwritten(tmp_path: Path):
    csv_path = _write_csv(
        tmp_path,
        "duplicates.csv",
        """
        name,score
        Alice,80
        Bob,70
        Alice,95
        """,
    )

    result = load_scores(csv_path)
    assert _extract_scores(result) == [("Alice", 80), ("Bob", 70), ("Alice", 95)]


# ---------------------------------------------------------------------------
# 2. 경계값 케이스 (Boundary)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "raw_score, expected_score",
    [
        ("0", 0),      # 하한 경계값
        ("100", 100),  # 상한 경계값
    ],
)
def test_score_boundary_values_included(tmp_path: Path, raw_score: str, expected_score: int):
    csv_path = _write_csv(
        tmp_path,
        f"boundary_{raw_score}.csv",
        f"""
        name,score
        EdgeUser,{raw_score}
        """,
    )

    result = load_scores(csv_path)
    assert _extract_scores(result) == [("EdgeUser", expected_score)]


def test_header_only_returns_empty_list(tmp_path: Path):
    csv_path = _write_csv(
        tmp_path,
        "header_only.csv",
        """
        name,score
        """,
    )

    result = load_scores(csv_path)
    assert _extract_scores(result) == []


def test_large_csv_performance_and_accuracy(tmp_path: Path):
    lines = ["name,score"] + [f"Student_{i},{i % 101}" for i in range(5000)]
    csv_path = _write_csv(tmp_path, "large.csv", "\n".join(lines) + "\n")

    result = load_scores(csv_path)
    scores = _extract_scores(result)
    assert len(scores) == 5000
    assert scores[0] == ("Student_0", 0)
    assert scores[-1] == ("Student_4999", 4999 % 101)


# ---------------------------------------------------------------------------
# 3. 예외 및 이상치/오류 행 케이스 (Exception & Invalid Rows)
# ---------------------------------------------------------------------------

def test_missing_file_raises_file_not_found_error(tmp_path: Path):
    missing_path = tmp_path / "does_not_exist.csv"

    with pytest.raises(FileNotFoundError):
        load_scores(missing_path)


@pytest.mark.parametrize(
    "bad_row",
    [
        "OutLow,-1",       # 범위 미만 (-1 < 0)
        "OutHigh,101",     # 범위 초과 (101 > 100)
        "MissingScore,",   # 결측치 (점수 비어있음)
        "NotANumber,abc",  # 비숫자 문자열
        "FloatScore,88.5", # 정수 외 형식 (구현 정책에 따라 스킵 대상)
        "OnlyOneColumn",   # 열 개수 불일치
    ],
)
def test_invalid_rows_skipped_while_preserving_valid_rows(tmp_path: Path, bad_row: str):
    csv_path = _write_csv(
        tmp_path,
        "mixed_valid_invalid.csv",
        f"""
        name,score
        ValidBefore,50
        {bad_row}
        ValidAfter,90
        """,
    )

    result = load_scores(csv_path)
    assert _extract_scores(result) == [("ValidBefore", 50), ("ValidAfter", 90)]
