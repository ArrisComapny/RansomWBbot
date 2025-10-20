import os
import platform
import random
import time

from selenium import webdriver
from contextlib import suppress
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchWindowException, TimeoutException

from database.models import Card
from .create_extension_proxy import create_firefox_proxy_addon

TIME_AWAIT = 5000


class WebDriver:

    def __init__(self, proxy, card: Card, profile_path: str, phone: str, user_agent: str) -> None:
        self.card = card
        self.proxy = proxy
        self.phone = phone
        self.profile_path = profile_path

        self.proxy_auth_path = os.path.join(os.getcwd(), f"proxy_auth")
        os.makedirs(self.proxy_auth_path, exist_ok=True)

        ext_path = create_firefox_proxy_addon(self.proxy_auth_path, self.proxy)

        bit = '64' if platform.machine().endswith('64') else ''

        self.options = Options()

        self.options.add_argument("-no-remote")
        self.options.add_argument("-profile")
        self.options.add_argument(self.profile_path)

        self.options.set_preference("general.useragent.override", user_agent)

        self.options.set_preference("dom.webdriver.enabled", False)
        self.options.set_preference("useAutomationExtension", False)
        self.options.set_preference("media.peerconnection.enabled", True)
        self.options.set_preference("privacy.trackingprotection.enabled", False)
        self.options.set_preference("intl.accept_languages", "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7")
        self.options.set_preference("toolkit.telemetry.reportingpolicy.firstRun", False)
        self.options.set_preference("app.update.auto", False)
        self.options.set_preference("app.update.enabled", False)

        self.options.binary_location = str(os.path.join(os.getcwd(),
                                                        f"browser/FirefoxPortable/App/Firefox{bit}/firefox.exe"))

        self.service = Service(executable_path=str(os.path.join(os.getcwd(), f"browser/geckodriver{bit}.exe")))

        self.driver = webdriver.Firefox(service=self.service, options=self.options)

        self.driver.install_addon(ext_path, temporary=True)

        self.driver.maximize_window()

    def start_wb(self):
        self.driver.get("https://www.wildberries.ru/")

        self.wait_full_load()

        self._random_pause()
        with suppress(TimeoutException):
            ok_btn = WebDriverWait(self.driver, 20).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button.cookies__btn"))
            )
            self.smooth_move_and_click(ok_btn)

    @staticmethod
    def _random_pause(start: int | float = 5, stop: int | float = 15) -> None:
        time.sleep(random.uniform(start, stop))

    def wait_full_load(self, timeout=30) -> None:
        """Ждём полной загрузки страницы (document.readyState == complete)."""
        WebDriverWait(self.driver,
                      timeout).until(lambda d: d.execute_script("return document.readyState") == "complete")

    def smooth_move_and_click(self, element) -> None:
        """Двигаем мышь к элементу и кликаем."""
        self.driver.execute_script("""
            const el = arguments[0];
            const rect = el.getBoundingClientRect();
            const x = rect.left + rect.width / 2;
            const y = rect.top + rect.height / 2;

            function trigger(type) {
                const event = new MouseEvent(type, {
                    bubbles: true,
                    cancelable: true,
                    view: window,
                    clientX: x,
                    clientY: y
                });
                el.dispatchEvent(event);
            }

            trigger('mousemove');
            trigger('mouseover');
            trigger('mousedown');
            trigger('mouseup');
            trigger('click');
        """, element)

    def request_code_btn(self):
        self._random_pause()
        request_code_btn = WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, 'button[data-test-id="auth-code-confirmation-get-code-btn"]')
            )
        )
        self.smooth_move_and_click(request_code_btn)

    def registration_account(self):
        self._random_pause()
        login_btn = WebDriverWait(self.driver, 20).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'a[data-wba-header-name="Login"]'))
        )
        self.smooth_move_and_click(login_btn)

        self._random_pause()
        phone_input = WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[inputmode="tel"]'))
        )
        self.smooth_move_and_click(phone_input)

        self._random_pause(1, 3)
        phone_input.clear()
        for digit in self.phone[1:]:
            phone_input.send_keys(digit)
            self._random_pause(0.1, 0.35)

        self._random_pause()
        phone_btn = WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'button[data-test-id="auth-phone-input-get-code-btn"]'))
        )
        self.smooth_move_and_click(phone_btn)

        self._random_pause()
        otp_inputs = WebDriverWait(self.driver, 20).until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, 'div[data-test-id="auth-code-confirmation-char-input"] input')
            )
        )

        code = input("Enter code: ")

        for input_element, digit in zip(otp_inputs, code):
            input_element.send_keys(digit)
            self._random_pause(0.1, 0.35)

    def filling_profile(self, name:str, gender:str) -> None:
        self._random_pause()
        self.wait_full_load()
        profile_btn = WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'a[data-wba-header-name="LK"]'))
        )
        self.smooth_move_and_click(profile_btn)

        self._random_pause()
        self.wait_full_load()
        name_btn = WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div[data-autotest-button="displayName"]'))
        )
        self.smooth_move_and_click(name_btn)

        self._random_pause()
        name_input = WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'input[name="firstName"]'))
        )
        self._random_pause(1, 3)
        name_input.clear()
        for digit in name:
            name_input.send_keys(digit)
            self._random_pause(0.1, 0.35)

        self._random_pause()
        gender = 'Male' if gender == 'Male' else 'Female'
        span_elem = WebDriverWait(self.driver, 20).until(
            EC.presence_of_element_located(
                (By.XPATH, f'//input[@name="gender" and @value="{gender}"]/following-sibling::span[1]')
            )
        )
        self.smooth_move_and_click(span_elem)

        self._random_pause()
        save_profile_btn = WebDriverWait(self.driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, '//button[normalize-space()="Сохранить"]'))
        )
        self.smooth_move_and_click(save_profile_btn)