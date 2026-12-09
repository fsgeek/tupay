import unittest
from primes import is_prime


class TestIsPrime(unittest.TestCase):

    def test_zero(self):
        self.assertFalse(is_prime(0))

    def test_one(self):
        self.assertFalse(is_prime(1))

    def test_two(self):
        self.assertTrue(is_prime(2))

    def test_large_prime(self):
        self.assertTrue(is_prime(999983))

    def test_composite(self):
        self.assertFalse(is_prime(100))


if __name__ == '__main__':
    unittest.main()
