"""
Example unit test
Following PyUnit/Unittest patterns
"""

import unittest


class TestExample(unittest.TestCase):
    """Example test class"""
    
    def test_basic(self):
        """Basic test example"""
        self.assertEqual(1 + 1, 2)
    
    def test_string(self):
        """String test example"""
        self.assertIn("test", "this is a test string")


if __name__ == "__main__":
    unittest.main()

