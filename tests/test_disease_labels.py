"""Run with: python -m unittest discover tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from disease_model import parse_disease_label


class DiseaseLabelTest(unittest.TestCase):
    def test_healthy_labels(self):
        for label, crop in (
            ("Healthy Tomato Plant", "Tomato"),
            ("Healthy Apple", "Apple"),
            ("Healthy Bell Pepper Plant", "Bell Pepper"),
            ("Healthy Corn (Maize) Plant", "Corn (Maize)"),
            ("Tomato___healthy", "Tomato"),
        ):
            self.assertEqual(parse_disease_label(label), (crop, "healthy", True))

    def test_disease_labels_are_unchanged(self):
        self.assertEqual(parse_disease_label("Tomato with Late Blight"), ("Tomato", "Late Blight", False))
        self.assertEqual(parse_disease_label("Apple Scab"), ("", "Apple Scab", False))
        self.assertEqual(parse_disease_label("Tomato Mosaic Virus"), ("", "Tomato Mosaic Virus", False))


if __name__ == "__main__":
    unittest.main()
