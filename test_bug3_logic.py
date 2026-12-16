import pytest

from bug3_logic import find_max, count_pass


def test_find_max_returns_largest_score_including_last_item():
    assert find_max([70, 85, 60, 95]) == 95


def test_find_max_with_one_score():
    assert find_max([42]) == 42


def test_find_max_with_empty_list_raises_index_error():
    with pytest.raises(IndexError):
        find_max([])


def test_count_pass_counts_scores_above_default_cutoff():
    assert count_pass([70, 85, 60, 95]) == 3


def test_count_pass_cutoff_boundary_is_not_a_pass():
    assert count_pass([59, 60, 61]) == 1


def test_count_pass_uses_custom_cutoff():
    assert count_pass([10, 20, 30], cutoff=20) == 1


def test_count_pass_with_empty_list():
    assert count_pass([]) == 0