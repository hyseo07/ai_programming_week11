import pytest
from load_scores import load_scores


# 정상 ①: 평범한 파일
def test_정상_파일을_읽는다():
    kept, skipped = load_scores("scores.csv")
    assert len(kept) == 5
    assert len(skipped) == 0


# 정상 ②: 빈 줄이 섞였을 때
def test_빈_줄은_건너뛴다(tmp_path):
    p = tmp_path / "blank.csv"
    p.write_text("name,score\n김하나,80\n\n이둘,90\n", encoding="utf-8")
    kept, skipped = load_scores(str(p))
    assert len(kept) == 2


# 정상 ③: 이름에 쉼표가 있을 때
def test_이름에_쉼표가_있어도_읽는다(tmp_path):
    p = tmp_path / "comma.csv"
    p.write_text('name,score\n"박세리, 주니어",95\n', encoding="utf-8")
    kept, skipped = load_scores(str(p))
    assert len(kept) == 1
    assert kept[0][0] == "박세리, 주니어"


# 예외 ①: 없는 파일
def test_없는_파일이면_오류가_난다():
    with pytest.raises(FileNotFoundError):
        load_scores("없는파일_12345.csv")


# 예외 ②: 헤더만 있는 파일
def test_헤더만_있으면_빈_결과가_나온다():
    kept, skipped = load_scores("empty.csv")
    assert kept == []
    assert skipped == []


# 경계 ①~③: 0점, 100점, 101점 (및 인접값)
@pytest.mark.parametrize(
    "점수, 유효한가",
    [
        (-1, False),
        (0, True),
        (1, True),
        (99, True),
        (100, True),
        (101, False),
    ],
)
def test_점수_경계값(tmp_path, 점수, 유효한가):
    p = tmp_path / "boundary.csv"
    p.write_text(f"name,score\n최경계,{점수}\n", encoding="utf-8")
    kept, skipped = load_scores(str(p))
    assert (len(kept) == 1) == 유효한가
