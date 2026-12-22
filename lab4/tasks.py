import string
from typing import Any, Dict, List

VOWELS_EN = set("aeiouy")
VOWELS_RU = set("аеёиоуыэюя")
ALL_VOWELS = VOWELS_EN | VOWELS_RU


def count_vowels(text: str) -> int:
    return sum(1 for ch in text.lower() if ch in ALL_VOWELS)


def find_common_elements(first: List[Any], second: List[Any]) -> List[Any]:
    second_set = set(second)
    seen = set()
    result: List[Any] = []
    for item in first:
        if item in second_set and item not in seen:
            seen.add(item)
            result.append(item)
    return result


def is_prime(n: int) -> bool:
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def is_pangram(text: str, alphabet: str = string.ascii_lowercase) -> bool:
    letters = {ch for ch in text.lower() if ch.isalpha()}
    return set(alphabet).issubset(letters)


def group_by_length(words: List[str]) -> Dict[int, List[str]]:
    grouped: Dict[int, List[str]] = {}
    for word in words:
        grouped.setdefault(len(word), []).append(word)
    return grouped


def compress_string(text: str) -> str:
    if not text:
        return ""
    parts: List[str] = []
    count = 1
    for i in range(1, len(text) + 1):
        if i < len(text) and text[i] == text[i - 1]:
            count += 1
        else:
            parts.append(f"{text[i - 1]}{count}")
            count = 1
    compressed = "".join(parts)
    return compressed if len(compressed) < len(text) else text


def is_strong_password(password: str) -> bool:
    if len(password) < 8:
        return False
    has_upper = any(ch.isupper() for ch in password)
    has_lower = any(ch.islower() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    has_special = any(ch in "!@#$%^&*" for ch in password)
    return all([has_upper, has_lower, has_digit, has_special])


def flatten_list(nested: List[Any]) -> List[Any]:
    result: List[Any] = []
    for item in nested:
        if isinstance(item, list):
            result.extend(flatten_list(item))
        else:
            result.append(item)
    return result


def word_frequency(text: str) -> Dict[str, int]:
    if not text.strip():
        return {}
    counts: Dict[str, int] = {}
    for raw_token in text.split():
        cleaned = raw_token.strip(string.punctuation + "«»—…").lower()
        if cleaned:
            counts[cleaned] = counts.get(cleaned, 0) + 1
    return counts


def divide_elements(numbers: List[float], divisor: float) -> List[float]:
    if divisor == 0:
        raise ValueError("Делитель не может быть равен нулю.")
    return [num / divisor for num in numbers]