from pprint import pprint
import requests
import json

text = input('Введите слово (на англ. языке): ')

url = f'https://cataas.com/cat/says/{text}'
response = requests.get(url)
print(response.status_code)

if response.status_code == 200:
    with open(f'{text}.jpg', 'wb') as file:
        file.write(response.content)
    print(f'Картинка успешно сохранена! код - {response.status_code}')
else:
    print(f'Получена ошибка {response.status_code}')

#from settings import token
token = input('Введите код доступа к Яндекс диску (token): ')

# создание папки на Яндех диске
requests.put('https://cloud-api.yandex.net/v1/disk/resources',
             params={'path': '/AIEPY-164'},
             headers={'Authorization': f'OAuth {token}'})

# получение ссылки для загрузки файла
response = requests.get('https://cloud-api.yandex.net/v1/disk/resources/upload',
                        params={'path': f'/AIEPY-164/{text}.jpg'},
                        headers={'Authorization': f'OAuth {token}'})
upload_link = response.json()['href']
# Чтение файла который нужно передать
with open(f'{text}.jpg', 'rb') as file:
    # отправка файла на Яндекс диск по полученной ссылке
    requests.put(upload_link, files={'file': file})

# ============ Запись на Яндекс диск размера файла в формате json ==============================
response = requests.get('https://cloud-api.yandex.net/v1/disk/resources',
                        params={'path': f'/AIEPY-164/{text}.jpg'},
                        headers={'Authorization': f'OAuth {token}'})
print(response.status_code)

# получение контента для файла с размером файла
report_data = [{'file_name': response.json()['name'], 'size': response.json()['size'] }]
json_bytes = json.dumps(report_data, ensure_ascii=False, indent=4).encode('utf-8')

# получение ссылки для загрузки файла
response = requests.get('https://cloud-api.yandex.net/v1/disk/resources/upload',
                        params={'path': f'/AIEPY-164/{text}.json', 'overwrite': 'true'},
                        headers={'Authorization': f'OAuth {token}'})
upload_link = response.json()['href']

requests.put(upload_link, data=json_bytes)