from selenium import webdriver
from pages.calculator_page import CalculatorPage

driver = webdriver.Chrome()
try:
    page = CalculatorPage(driver).open()
    result = page.calculate(3, 4, "+")
    print("Результат 3 + 4 =", result)
finally:
    driver.quit()