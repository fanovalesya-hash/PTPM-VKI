from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class CalculatorPage:
    URL = "https://www.globalsqa.com/angularJs-protractor/SimpleCalculator/"

    _FIRST_INPUT     = (By.CSS_SELECTOR, "input[ng-model='a']")
    _SECOND_INPUT    = (By.CSS_SELECTOR, "input[ng-model='b']")
    _OPERATOR_SELECT = (By.CSS_SELECTOR, "select[ng-model='operation']")
    _GO_BUTTON       = (By.ID, "gobutton")
    _RESULT          = (By.CSS_SELECTOR, "b.result")

    def __init__(self, driver):
        self.driver = driver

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
        Select(self.driver.find_element(*self._OPERATOR_SELECT)) \
            .select_by_visible_text(op)
        return self

    def click_go(self):
        try:
            self.driver.find_element(*self._GO_BUTTON).click()
        except Exception:
            pass
        return self

    def get_result(self):
        wait = WebDriverWait(self.driver, 5)
        el = wait.until(EC.visibility_of_element_located(self._RESULT))

        wait.until(lambda d: "{{" not in el.text)

        return el.text.split("=")[-1].strip()

    def calculate(self, a, b, op):
        return (
            self.enter_first_number(a)
                .enter_second_number(b)
                .select_operation(op)
                .click_go()
                .get_result()
        )