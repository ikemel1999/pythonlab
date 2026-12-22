import unittest

from lab4.tasks import (
    compress_string,
    count_vowels,
    divide_elements,
    find_common_elements,
    is_prime,
)


class TestLab4Unittest(unittest.TestCase):
    def test_count_vowels(self) -> None:
        self.assertEqual(count_vowels(""), 0)
        self.assertEqual(count_vowels("bcdfg 123!"), 0)
        self.assertEqual(count_vowels("Hello, World!"), 3)
        self.assertEqual(count_vowels("ПриВет, Мир! 2026"), 4)

    def test_find_common_elements(self) -> None:
        self.assertEqual(find_common_elements([1, 2, 3, 2, 4], [2, 4, 4, 5]), [2, 4])
        self.assertEqual(find_common_elements([1, 2], [3, 4]), [])
        self.assertEqual(find_common_elements([], [1, 2]), [])
        self.assertEqual(find_common_elements(["a", "b", "a", "c"], ["c", "a"]), ["a", "c"])

    def test_is_prime(self) -> None:
        for edge in (-10, -1, 0, 1):
            self.assertFalse(is_prime(edge))
        self.assertFalse(is_prime(4))
        self.assertFalse(is_prime(100))
        self.assertTrue(is_prime(2))
        self.assertTrue(is_prime(17))
        self.assertTrue(is_prime(104729))

    def test_compress_string(self) -> None:
        self.assertEqual(compress_string("aabcccccaaa"), "a2b1c5a3")
        self.assertEqual(compress_string("abcd"), "abcd")
        self.assertEqual(compress_string("z"), "z")
        self.assertEqual(compress_string(""), "")

    def test_divide_elements(self) -> None:
        self.assertEqual(divide_elements([10, -20, 5.0], 2), [5.0, -10.0, 2.5])
        with self.assertRaises(ValueError):
            divide_elements([1, 2, 3], 0)


if __name__ == "__main__":
    unittest.main()