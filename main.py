import os
import shutil
import random

from typing import Generator

from database.models import Card
from web_driver.wd import WebDriver
from config import PROXY, CHANGE_PROXY_URL, TEST_PHONE, TEST_CARD
from proxy.new_proxy_ip import new_proxy_ip


class AuthException(Exception):
    """Кастомный класс ошибки"""

    def __init__(self, message: str = ''):
        self.message = message
        super().__init__(self.message)


def user_agent_generator(file_path: str) -> Generator[str, None, None]:
    with open(file_path, "r", encoding="utf-8") as f:
        user_agents = [line.strip() for line in f if line.strip()]

    random.shuffle(user_agents)

    idx = 0
    while True:
        yield user_agents[idx]
        idx = (idx + 1) % len(user_agents)

def name_generator(file_path: str) -> Generator[tuple, None, None]:
    with open(file_path, "r", encoding="utf-8") as f:
        names = [tuple(line.strip().split(';')) for line in f if line.strip()]

    random.shuffle(names)

    idx = 0
    while True:
        yield names[idx]
        idx = (idx + 1) % len(names)

gen_user_agent = user_agent_generator("user_agents.txt")
gen_name = name_generator("russian_names.txt")


def main():
    phone = TEST_PHONE
    card = Card(card_number=TEST_CARD.get('card_number'),
                cardholder_name=TEST_CARD.get('cardholder_name'),
                expiration_month=TEST_CARD.get('expiration_month'),
                expiration_year=TEST_CARD.get('expiration_year'),
                cvv=TEST_CARD.get('cvv'))
    user_agent = next(gen_user_agent)
    name, gender = next(gen_name)

    if not new_proxy_ip(url=CHANGE_PROXY_URL):
        raise AuthException('Ошибка прокси')

    profile_path = os.path.join(os.getcwd(), f"profile/{phone}")

    if os.path.exists(profile_path):
        print(f'Создаю машину: {user_agent}')

        driver = WebDriver(proxy=PROXY, card=card, profile_path=profile_path, phone=phone, user_agent=user_agent)
        print(f'Начинаю создание профиля на номер: +{phone}')
        driver.start_wb()
        # try:
        #     shutil.rmtree(profile_path)
        # except PermissionError:
        #     raise AuthException(f'Ошибка удаления профиля по пути {profile_path}')
        # except Exception as e:
        #     raise AuthException(str(e))
    else:
        os.makedirs(profile_path, exist_ok=True)

        print(f'Создаю машину: {user_agent}')

        driver = WebDriver(proxy=PROXY, card=card, profile_path=profile_path, phone=phone, user_agent=user_agent)
        print(f'Начинаю создание профиля на номер: +{phone}')
        driver.start_wb()
        driver.registration_account()
        print(f'Начинаю заполнять профиль: Имя - {name}; Пол - {gender}')
        driver.filling_profile(name=name, gender=gender)


if __name__ == '__main__':
    try:
        main()
    except AuthException as e:
        print(str(e))
