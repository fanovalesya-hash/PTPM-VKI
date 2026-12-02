import unittest
from selenium import webdriver
from pages.calculator_page import CalculatorPage


class TestSimpleCalculator(unittest.TestCase):

    def setUp(self):
        self.driver = webdriver.Chrome()
        self.page = CalculatorPage(self.driver)
        self.page.open()

    def tearDown(self):
        self.driver.quit()


    def test_addition(self):
        result = self.page.calculate(10, 5, "+")
        self.assertEqual(result, "15")

    def test_subtraction(self):
        result = self.page.calculate(10, 4, "-")
        self.assertEqual(result, "6")

    def test_multiplication(self):
        result = self.page.calculate(6, 7, "*")
        self.assertEqual(result, "42")

    def test_division(self):
        result = self.page.calculate(20, 4, "/")
        self.assertEqual(result, "5")


    def test_addition_with_negative_numbers(self):
        result = self.page.calculate(-10, 5, "+")
        self.assertEqual(result, "-5")

    def test_subtraction_to_negative_result(self):
        result = self.page.calculate(5, 10, "-")
        self.assertEqual(result, "-5")

    def test_multiplication_by_zero(self):
        result = self.page.calculate(123, 0, "*")
        self.assertEqual(result, "0")

    def test_division_with_fraction_result(self):
        result = self.page.calculate(1, 4, "/")
        self.assertEqual(result, "0.25")


    def test_division_by_zero(self):
        result = self.page.calculate(10, 0, "/")
        self.assertEqual(result, "null")


if __name__ == "__main__":
    unittest.main()