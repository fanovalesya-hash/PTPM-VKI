"""Page Object для страницы Simple Calculator (GlobalsQA)."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class CalculatorPage:
    """Инкапсулирует все взаимодействия с UI калькулятора."""

    URL = "https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/"

    # --- Приватные локаторы ---
    _FIRST_INPUT     = (By.CSS_SELECTOR, "input[ng-model='a']")
    _SECOND_INPUT    = (By.CSS_SELECTOR, "input[ng-model='b']")
    _OPERATOR_SELECT = (By.CSS_SELECTOR, "select[ng-model='operation']")
    _GO_BUTTON       = (By.ID, "gobutton")
    _RESULT          = (By.CSS_SELECTOR, "b.result")

    def __init__(self, driver):
        self.driver = driver

    # --- Действия ---
    def open(self):
        self.driver.get(self.URL)
        return self

    def enter_first_number(self, value):
        el = self.driver.find_element(*self._FIRST_INPUT)
        el.clear()
        el.send_keys(str(value))
        return self

    def enter_second_number(self, value):
        el = self.driver.find_element(*self._SECOND_INPUT)
        el.clear()
        el.send_keys(str(value))
        return self

    def select_operation(self, op):
        """op — видимый текст опции: '+', '-', '*', '/'."""
        Select(self.driver.find_element(*self._OPERATOR_SELECT)) \
            .select_by_visible_text(op)
        return self

    def click_go(self):
        try:
            self.driver.find_element(*self._GO_BUTTON).click()
        except Exception:
            # Если кнопки Go нет, AngularJS обновит результат автоматически
            pass
        return self

    # --- Чтение результата ---
    def get_result(self):
        wait = WebDriverWait(self.driver, 5)
        el = wait.until(EC.visibility_of_element_located(self._RESULT))

        # Ждём, пока AngularJS обработает шаблон и уберёт "{{calculate()}}"
        wait.until(lambda d: "{{" not in el.text)

        # Текст выглядит как "3 + 4 = 7". Возвращаем только число "7".
        return el.text.split("=")[-1].strip()

    # --- Композитный метод для удобства ---
    def calculate(self, a, b, op):
        return (
            self.enter_first_number(a)
                .enter_second_number(b)
                .select_operation(op)
                .click_go()
                .get_result()
        )