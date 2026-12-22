import pytest

from lab4.tasks import (
    divide_elements,
    flatten_list,
    group_by_length,
    is_pangram,
    is_strong_password,
    word_frequency,
)


@pytest.fixture
def sample_texts() -> dict[str, str]:
    return {
        "mixed": "Cat, cat! Dog? Dog, dog; bird.",
        "empty": "   ",
        "punct": "...Hello, world!!",
    }


def test_is_pangram() -> None:
    assert is_pangram("The quick brown fox jumps over the lazy dog!") is True
    assert is_pangram("The quick brown fox jumps over the lazy dg") is False
    assert is_pangram("") is False
    assert is_pangram("12345!@#$%") is False


def test_group_by_length() -> None:
    assert group_by_length(["cat", "dog", "a", "bird", "tree"]) == {
        3: ["cat", "dog"],
        1: ["a"],
        4: ["bird", "tree"],
    }
    assert group_by_length(["hi", "go", "ok"]) == {2: ["hi", "go", "ok"]}
    assert group_by_length([]) == {}
    assert group_by_length(["", "a", ""]) == {0: ["", ""], 1: ["a"]}


@pytest.mark.parametrize(
    "password,expected",
    [
        ("Str0ng!Pass", True),
        ("S0!a", False),
        ("StrongPass!", False),
        ("str0ng!pass", False),
        ("STR0NG!PASS", False),
        ("StrongPass1", False),
    ],
)
def test_is_strong_password(password: str, expected: bool) -> None:
    assert is_strong_password(password) is expected


def test_flatten_list() -> None:
    assert flatten_list([1, 2, 3]) == [1, 2, 3]
    assert flatten_list([1, [2, [3, 4], 5], 6]) == [1, 2, 3, 4, 5, 6]
    assert flatten_list([[], [1, []], [[]]]) == [1]
    assert flatten_list([]) == []


def test_word_frequency(sample_texts: dict[str, str]) -> None:
    assert word_frequency(sample_texts["mixed"]) == {"cat": 2, "dog": 3, "bird": 1}
    assert word_frequency(sample_texts["empty"]) == {}
    assert word_frequency(sample_texts["punct"]) == {"hello": 1, "world": 1}


def test_divide_elements_pytest() -> None:
    assert divide_elements([6, -3, 1.5], 3) == [2.0, -1.0, 0.5]
    with pytest.raises(ValueError):
        divide_elements([1, 2], 0)