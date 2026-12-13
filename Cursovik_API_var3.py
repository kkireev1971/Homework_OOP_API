import requests
import json

text = input('Введите слово (на англ. языке): ')

url = f'https://cataas.com/cat/says/{text}'
response = requests.get(url)
print(response.status_code)

if response.status_code == 200:
    with open(f'{text}.jpg', 'wb') as file:
        file.write(response.content)
    print(f'Картинка успешно сохранена! код: {response.status_code}')
else:
    print(f'Получена ошибка! код: {response.status_code}')
    exit()

# Ввод токена и названия папки
token = input('Введите код доступа к Яндекс диску (token): ')
folder = 'AIEPY-164'

# создание папки на Яндех диске
response = requests.put('https://cloud-api.yandex.net/v1/disk/resources',
             params={'path': f'/{folder}'},
             headers={'Authorization': f'OAuth {token}'})
if response.status_code in {201, 409}:
    print(f'Папка готова! код: {response.status_code}')
else:
    print(f'Папка не создана! код: {response.status_code}')
    exit()
# получение ссылки для загрузки файла
response = requests.get('https://cloud-api.yandex.net/v1/disk/resources/upload',
                        params={'path': f'/{folder}/{text}.jpg'},
                        headers={'Authorization': f'OAuth {token}'})
if response.status_code != 200:
    print(f'Не удалось получить ссылку для загрузки файла, код: {response.status_code}')
    exit()
upload_link = response.json()['href']

# Чтение файла который нужно передать
with open(f'{text}.jpg', 'rb') as file:
    # отправка файла на Яндекс диск по полученной ссылке
    res_upload = requests.put(upload_link, files={'file': file})
    if res_upload.status_code == 201:
        print(f'Файл {text} успешно загружен (код: 201)')
    else:
        print(f'Ошибка загрузки файла! код: {res_upload.status_code}')
        exit()

# ============ Запись на Яндекс диск размера файла в формате json ==============================
response = requests.get('https://cloud-api.yandex.net/v1/disk/resources',
                        params={'path': f'/{folder}/{text}.jpg'},
                        headers={'Authorization': f'OAuth {token}'})
if response.status_code == 200:
    print(f'Метаданные получены! код: {response.status_code}')
else:
    print(f'Получена ошибка! код: {response.status_code}')
    exit()
#print(response.status_code)

# получение контента из jpg файла для файла size.json
new_file_data = {'file_name': response.json()['name'], 'size': response.json()['size']}

# Проверяем, существует ли уже файл size.json на Яндекс.Диске
download_res = requests.get('https://cloud-api.yandex.net/v1/disk/resources/download',
    params={'path': f'/{folder}/size.json'},
    headers={'Authorization': f'OAuth {token}'},
)

if download_res.status_code == 200:
    # Если файл уже есть — скачиваем его и берем старый список записей
    download_link = download_res.json()['href']
    report_data = requests.get(download_link).json()
else:
    # Если файла еще нет (код 404) — создаем новый пустой список
    report_data = []

report_data.append(new_file_data)
json_bytes = json.dumps(report_data, ensure_ascii=False, indent=4).encode('utf-8')

# получение ссылки для загрузки файла
response = requests.get('https://cloud-api.yandex.net/v1/disk/resources/upload',
                        params={'path': f'/{folder}/size.json', 'overwrite': 'true'},
                        headers={'Authorization': f'OAuth {token}'})
if response.status_code != 200:
    print(f'Не удалось получить ссылку для загрузки файла size.json, код: {response.status_code}')
    exit()
upload_link = response.json()['href']

# загрузка данных в файл json
res_upload = requests.put(upload_link, data=json_bytes)
if res_upload.status_code == 201:
    print(f'Файл size.json успешно загружен (код: 201)')
else:
    print(f'Ошибка загрузки файла! код: {res_upload.status_code}')
    exit()
