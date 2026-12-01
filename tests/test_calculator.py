import unittest
from selenium import webdriver
from pages.calculator_page import CalculatorPage


class TestSimpleCalculator(unittest.TestCase):
    """Набор тестов для проверки арифметических операций калькулятора."""

    def setUp(self):
        """Вызывается перед каждым тестом. Инициализация браузера."""
        self.driver = webdriver.Chrome()
        self.page = CalculatorPage(self.driver)
        self.page.open()

    def tearDown(self):
        """Вызывается после каждого теста. Закрытие браузера."""
        self.driver.quit()

    # ---------------- ТЕСТЫ ----------------

    def test_addition(self):
        """Тест сложения: 10 + 5 = 15"""
        result = self.page.calculate(10, 5, "+")
        self.assertEqual(result, "15")

    def test_subtraction(self):
        """Тест вычитания: 10 - 4 = 6"""
        result = self.page.calculate(10, 4, "-")
        self.assertEqual(result, "6")

    def test_multiplication(self):
        """Тест умножения: 6 * 7 = 42"""
        result = self.page.calculate(6, 7, "*")
        self.assertEqual(result, "42")

    def test_division(self):
        """Тест деления: 20 / 4 = 5"""
        result = self.page.calculate(20, 4, "/")
        self.assertEqual(result, "5")

    # ---------------- ГРАНИЧНЫЕ ЗНАЧЕНИЯ ----------------

    def test_addition_with_negative_numbers(self):
        """Сложение с отрицательными числами: -10 + 5 = -5"""
        result = self.page.calculate(-10, 5, "+")
        self.assertEqual(result, "-5")

    def test_subtraction_to_negative_result(self):
        """Вычитание с отрицательным результатом: 5 - 10 = -5"""
        result = self.page.calculate(5, 10, "-")
        self.assertEqual(result, "-5")

    def test_multiplication_by_zero(self):
        """Умножение на ноль: 123 * 0 = 0"""
        result = self.page.calculate(123, 0, "*")
        self.assertEqual(result, "0")

    def test_division_with_fraction_result(self):
        """Деление с дробным результатом: 1 / 4 = 0.25"""
        result = self.page.calculate(1, 4, "/")
        self.assertEqual(result, "0.25")

    # ---------------- ОБРАБОТКА ОШИБОК ----------------

    def test_division_by_zero(self):
        """
        Деление на ноль: 10 / 0.
        В AngularJS при делении на ноль результатом будет строка 'null'.
        """
        result = self.page.calculate(10, 0, "/")
        self.assertEqual(result, "null")


if __name__ == "__main__":
    unittest.main()