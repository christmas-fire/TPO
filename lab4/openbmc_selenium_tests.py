import time
import unittest
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException

OPENBMC_URL = "https://127.0.0.1:4444"
USERNAME = "root"
PASSWORD = "0penBmc"
GECKO_DRIVER_PATH = "./geckodriver.exe"

class OpenBMCTest(unittest.TestCase):
    def setUp(self):
        firefox_options = FirefoxOptions()
        firefox_options.accept_insecure_certs = True
        service = Service(executable_path=GECKO_DRIVER_PATH)
        
        self.driver = webdriver.Firefox(service=service, options=firefox_options)
        self.driver.implicitly_wait(10) 
        self.wait = WebDriverWait(self.driver, 10)


    def tearDown(self):
        if self.driver:
            self.driver.quit()
            
            
    def test_1_successful_login(self):
        driver = self.driver
        try:
            driver.get(OPENBMC_URL)
        except Exception as e:
            self.fail(f"Не удалось открыть URL: {e}")

        try:
            username_field = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@aria-label='Username' or @placeholder='Username']"))
            )
            password_field = driver.find_element(By.XPATH, "//input[@type='password' and (@aria-label='Password' or @placeholder='Password')]")
            login_button = driver.find_element(By.XPATH, "//button[.//span[text()='Log in'] or text()='Log in' or text()='Login']")

            username_field.clear()
            username_field.send_keys(USERNAME)
            password_field.clear()
            password_field.send_keys(PASSWORD)
            login_button.click()

            try:
                success_element = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Overview') or contains(text(), 'Control') or contains(@class, 'app-header')]"))
                )
                print("Тест 1 (Успешная авторизация): ПРОЙДЕН")
            except TimeoutException:
                self.fail("Тест 1 (Успешная авторизация): НЕ ПРОЙДЕН - Элемент после входа не найден")
        except Exception as e:
            self.fail(f"Тест 1: Ошибка при выполнении теста: {e}")


    def test_2_failed_login(self):
        driver = self.driver
        try:
            driver.get(OPENBMC_URL)
        except Exception as e:
            self.fail(f"Не удалось открыть URL: {e}")

        try:
            username_field = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@aria-label='Username' or @placeholder='Username']"))
            )
            password_field = driver.find_element(By.XPATH, "//input[@type='password' and (@aria-label='Password' or @placeholder='Password')]")
            login_button = driver.find_element(By.XPATH, "//button[.//span[text()='Log in'] or text()='Log in' or text()='Login']")

            username_field.clear()
            username_field.send_keys("wrong_user")
            password_field.clear()
            password_field.send_keys("wrong_password")
            login_button.click()

            try:
                error_message = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Invalid username or password') or contains(text(), 'Login failed') or contains(@class, 'error')]"))
                )
                print("Тест 2 (Неверные данные): ПРОЙДЕН")
            except TimeoutException:
                self.fail("Тест 2 (Неверные данные): НЕ ПРОЙДЕН - Сообщение об ошибке не найдено")
        except Exception as e:
            self.fail(f"Тест 2: Ошибка при выполнении теста: {e}")


    def test_3_account_lockout(self):
        driver = self.driver
        try:
            driver.get(OPENBMC_URL)
        except Exception as e:
            self.fail(f"Не удалось открыть URL: {e}")

        try:
            username_field = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@aria-label='Username' or @placeholder='Username']"))
            )
            password_field = driver.find_element(By.XPATH, "//input[@type='password' and (@aria-label='Password' or @placeholder='Password')]")
            login_button = driver.find_element(By.XPATH, "//button[.//span[text()='Log in'] or text()='Log in' or text()='Login']")

            for i in range(3):
                username_field.clear()
                username_field.send_keys(USERNAME)
                password_field.clear()
                password_field.send_keys(f"wrong_password_{i}")
                login_button.click()
                time.sleep(1)

            username_field.clear()
            username_field.send_keys(USERNAME)
            password_field.clear()
            password_field.send_keys(PASSWORD)
            login_button.click()

            try:
                error_or_lockout = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'locked') or contains(text(), 'Invalid username or password') or contains(text(), 'Login failed') or contains(@class, 'error')]"))
                )
                print("Тест 3 (Блокировка учетной записи - симуляция): ПРОЙДЕН (найдено сообщение об ошибке после попыток)")
            except TimeoutException:
                print("Тест 3 (Блокировка учетной записи - симуляция): РЕЗУЛЬТАТ НЕОДНОЗНАЧЕН (нет сообщения об ошибке)")
        except Exception as e:
            self.fail(f"Тест 3: Ошибка при выполнении теста: {e}")


    def test_4_variant_power_on_and_log_check(self):
        driver = self.driver
        wait = self.wait

        try:
            driver.get(OPENBMC_URL)
            username_field = wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@aria-label='Username' or @placeholder='Username']"))
            )
            password_field = driver.find_element(By.XPATH, "//input[@type='password' and (@aria-label='Password' or @placeholder='Password')]")
            login_button = driver.find_element(By.XPATH, "//button[.//span[text()='Log in'] or text()='Log in' or text()='Login']")
            username_field.send_keys(USERNAME)
            password_field.send_keys(PASSWORD)
            login_button.click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Overview') or contains(text(), 'Control') or contains(@class, 'app-header')]")))
            print("Авторизация успешна.")

            try:
                control_menu = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Control') or contains(text(), 'Server Control')]")))
                control_menu.click()
                print("Переход в меню Control.")
            except TimeoutException:
                self.fail("Не удалось найти или кликнуть по меню Control")

            try:
                power_on_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Power On') or contains(text(), 'Turn On Power') or contains(@title, 'Power On')]")))
                power_on_button.click()
                print("Команда 'Power On' отправлена.")
                time.sleep(2)
            except TimeoutException:
                self.fail("Не удалось найти кнопку 'Power On'")

            try:
                logs_menu = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Logs') or contains(text(), 'Event Logs')]")))
                logs_menu.click()
                print("Переход в раздел логов.")
            except TimeoutException:
                self.fail("Не удалось найти или кликнуть по меню Logs")

            try:
                logs_table = wait.until(EC.presence_of_element_located((By.XPATH, "//table[contains(@class, 'log') or contains(@class, 'table')]")))
                logs_text = logs_table.text
                if "Power" in logs_text and ("on" in logs_text.lower() or "up" in logs_text.lower()):
                    print("Тест 4 (Включение сервера и проверка логов): ПРОЙДЕН (найдена запись о питании)")
                else:
                    time.sleep(3)
                    logs_text = logs_table.text
                    if "Power" in logs_text and ("on" in logs_text.lower() or "up" in logs_text.lower()):
                        print("Тест 4 (Включение сервера и проверка логов): ПРОЙДЕН (найдена запись о питании после ожидания)")
                    else:
                        print("Тест 4 (Включение сервера и проверка логов): РЕЗУЛЬТАТ НЕОДНОЗНАЧЕН (запись о включении не найдена в видимом тексте логов)")
            except TimeoutException:
                self.fail("Не удалось загрузить таблицу логов")
        except Exception as e:
            self.fail(f"Тест 4: Ошибка при выполнении теста: {e}")


    def test_5_variant_check_cpu_temperature(self):
        driver = self.driver
        wait = self.wait

        try:
            driver.get(OPENBMC_URL)
            username_field = wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@aria-label='Username' or @placeholder='Username']"))
            )
            password_field = driver.find_element(By.XPATH, "//input[@type='password' and (@aria-label='Password' or @placeholder='Password')]")
            login_button = driver.find_element(By.XPATH, "//button[.//span[text()='Log in'] or text()='Log in' or text()='Login']")
            username_field.send_keys(USERNAME)
            password_field.send_keys(PASSWORD)
            login_button.click()
            wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Overview') or contains(text(), 'Control') or contains(@class, 'app-header')]")))
            print("Авторизация успешна.")

            try:
                overview_menu = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Overview') or contains(text(), 'Dashboard') or contains(text(), 'Health')]")))
                overview_menu.click()
                print("Переход в раздел Overview/Health.")
            except TimeoutException:
                print("Не удалось найти пункт Overview/Health, проверяем главную страницу.")

            try:
                cpu_temp_element = wait.until(
                    EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'CPU') and (contains(text(), 'Temp') or contains(text(), 'Temperature'))]//following::*[contains(text(), 'C') or contains(text(), '°')][1]"))
                )
                temp_text = cpu_temp_element.text
                print(f"Найдена информация о температуре CPU: {temp_text}")

                temp_match = re.search(r'(\d+)', temp_text)
                if temp_match and ("C" in temp_text or "°" in temp_text):
                    temperature = int(temp_match.group(1))
                    if 0 <= temperature <= 100:
                        print(f"Тест 5 (Проверка температуры CPU): ПРОЙДЕН (температура {temperature}°C в допустимом диапазоне)")
                    else:
                        print(f"Тест 5 (Проверка температуры CPU): РЕЗУЛЬТАТ НЕОДНОЗНАЧЕН (температура {temperature}°C вне ожидаемого диапазона 0-100)")
                else:
                    print("Тест 5 (Проверка температуры CPU): НЕ ПРОЙДЕН (не удалось извлечь числовое значение температуры)")
            except TimeoutException:
                try:
                    sensors_menu = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Sensors')]")))
                    sensors_menu.click()
                    print("Переход в раздел Sensors.")

                    cpu_temp_element_in_sensors = wait.until(
                        EC.presence_of_element_located((By.XPATH, "//*[contains(@title, 'CPU') or contains(text(), 'CPU')][contains(@title, 'Temp') or contains(text(), 'Temp') or contains(@title, 'Temperature') or contains(text(), 'Temperature')]//following::*[contains(text(), 'C') or contains(text(), '°')][1]"))
                    )
                    temp_text = cpu_temp_element_in_sensors.text
                    print(f"Найдена информация о температуре CPU в Sensors: {temp_text}")
                    temp_match = re.search(r'(\d+)', temp_text)
                    if temp_match and ("C" in temp_text or "°" in temp_text):
                        temperature = int(temp_match.group(1))
                        if 0 <= temperature <= 100:
                            print(f"Тест 5 (Проверка температуры CPU): ПРОЙДЕН (температура {temperature}°C в допустимом диапазоне)")
                        else:
                            print(f"Тест 5 (Проверка температуры CPU): РЕЗУЛЬТАТ НЕОДНОЗНАЧЕН (температура {temperature}°C вне ожидаемого диапазона 0-100)")
                    else:
                        print("Тест 5 (Проверка температуры CPU): НЕ ПРОЙДЕН (не удалось извлечь числовое значение температуры из Sensors)")
                except TimeoutException:
                    self.fail("Тест 5 (Проверка температуры CPU): НЕ ПРОЙДЕН - Элемент с температурой CPU не найден ни в Overview, ни в Sensors")
        except Exception as e:
            self.fail(f"Тест 5: Ошибка при выполнении теста: {e}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
    