import time
import requests

def new_proxy_ip(url: str) -> bool:
    try:
        for _ in range(3):
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                print('IP успешно сменен')
                return True
            elif r.status_code == 400:
                print(r.text)
                time.sleep(60)
            else:
                raise Exception(f'{r.status_code}, {r.text}')
        else:
            raise Exception('Не удалось сменить IP')
    except Exception as e:
        print(f'Ошибка получения IP: {e}')
        return False
