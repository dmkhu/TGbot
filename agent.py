import requests
import yaml
import base64


class Agent:
    def __init__(self,
                model: str,
                base_url: str, 
                system_prompt: str, 
                temperature: float = 0.7):
        self.model = model
        self.base_url = base_url
        self.system_prompt = system_prompt
        self.temperature = temperature

    def ask(self, user_prompt: str) -> str:
        try:
            resp = requests.post(
    self.base_url,
    json = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user",   "content": user_prompt},
                ],
                "stream": False,
                "think": False,
                "options": {
                    "temperature": self.temperature,
                    "num_predict": 20000,
                },
            }
)
            return resp.json()["message"]["content"]
        except Exception as e:
            return f"[{self.model}] Ошибка: {e}"
        
    @classmethod
    def create(cls, name: str) -> "Agent":
        with open('agents.yaml', 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        cfg = data["agents"][name]
        return cls(
            model=cfg["model"],
            base_url=cfg["base_url"],
            system_prompt=cfg["system_prompt"],
            temperature=cfg.get("temperature", 0.7),
        )

    def save(self, text: str, filename: str) -> str:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(text)
        return filename

    def check(self, text: str):
        if("'''OK'''" in text):
            return 0
        return 1

    def deploy(self, file_path="index.html", token= None, branch="main"):

        # Конфигурация репозитория
        owner = "dmkhu"
        repo = "testAI"
        target_path = file_path # Путь внутри репозитория
        
        # Читаем и кодируем содержимое файла в Base64 (требование GitHub API)
        with open(file_path, "rb") as f:
            content_bytes = f.read()
            content_b64 = base64.b64encode(content_bytes).decode("utf-8")
        
        # Заголовки для API
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        
        # URL для работы с содержимым файла
        api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{target_path}"
        
        # Шаг 1: Проверяем, существует ли файл (чтобы получить SHA для обновления)
        sha = None
        response = requests.get(api_url, headers=headers)
        
        if response.status_code == 200:
            # Файл существует — сохраняем SHA
            sha = response.json().get("sha")
            print(f"Файл найден (SHA: {sha}). Будет выполнено обновление.")
        elif response.status_code == 404:
            print("Файл не найден. Будет создан новый.")
        else:
            # Другие ошибки (например, проблемы с доступом)
            raise Exception(f"Ошибка при проверке файла: {response.status_code} - {response.text}")
        
        # Шаг 2: Формируем данные для PUT запроса
        data = {
            "message": "Deploy index.html via Python API",
            "content": content_b64,
            "branch": branch
        }
        
        if sha:
            data["sha"] = sha  # Обязательно для перезаписи существующего файла
        
        # Шаг 3: Отправляем запрос на создание/обновление
        put_response = requests.put(api_url, headers=headers, json=data)
        
        # Обработка результата
        if put_response.status_code in [200, 201]:
            put_response.json()
            print(f"Успех! Файл задеплоен.")
            print("Надо подождать минуту пока изменения вступят в силу\nhttps://dmkhu.github.io/testAI/")
            return True
        else:
            print(f"Ошибка деплоя: {put_response.status_code}")
            print(put_response.text)
            return False