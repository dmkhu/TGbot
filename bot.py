import time
import requests
import threading
from pipeline import run_pipeline
from tokens import get_token

BOT_TOKEN = get_token("BOT_TOKEN")
WORKER_URL = get_token("WORKER_URL")
API_URL = f"{WORKER_URL}/bot{BOT_TOKEN}"
CHAT = int(get_token("CHAT"))

last_update_id = 0


def get_updates(offset=0, timeout=30):
    try:
        response = requests.get(
            f"{API_URL}/getUpdates",
            params={"offset": offset, "timeout": timeout},
            timeout=timeout + 10,
        )
        data = response.json()
        if data.get("ok"):
            return data["result"]
        return []
    except requests.exceptions.RequestException as e:
        print(f"Ошибка сети: {e}")
        return []


def send_message(chat_id, text, reply_to=None):
    payload = {"chat_id": chat_id, "text": text}
    if reply_to:
        payload["reply_to_message_id"] = reply_to
    try:
        requests.post(f"{API_URL}/sendMessage", json=payload, timeout=10)
    except requests.exceptions.RequestException as e:
        print(f"Ошибка отправки: {e}")


def _run_pipeline_async(chat_id, prompt, message_id):
    """Фоновой поток: гоняет пайплайн и пишет результат в чат."""
    try:
        send_message(chat_id, "🛠 Принял задачу, генерирую сайт…")
        result = run_pipeline(prompt)
        send_message(
            chat_id,
            f"✅ Готово!\nСайт: {result['file']}\nПодожди 2 минуты пока обновится!",
            reply_to=message_id,
        )
    except Exception as e:
        # Падение пайплайна не роняет бота — ловим и сообщаем пользователю
        send_message(chat_id, f"❌ Ошибка пайплайна: {e}", reply_to=message_id)


def handle_message(message):
    chat_id = message["chat"]["id"]
    text = message.get("text", "")
    message_id = message.get("message_id")

    if text == "/start":
        name = message["from"].get("first_name", "друг")
        send_message(chat_id, f"Привет, {name}! 👋\nЯ умею создавать сайты по одному твоему сообщению.")
    elif text == "/help":
        send_message(chat_id, "Отправь описание сайта — я сгенерирую и задеплою его.")
    elif text:
        # Запускаем в отдельном потоке, чтобы не блокировать long polling
        if chat_id == CHAT:
            threading.Thread(
                target=_run_pipeline_async,
                args=(chat_id, text, message_id),
                daemon=True,
            ).start()
        else: send_message(chat_id, "❌Доступ запрещен!❌")


def main():
    global last_update_id
    print("Бот запущен. Нажмите Ctrl+C для остановки.")

    while True:
        try:
            updates = get_updates(offset=last_update_id + 1, timeout=30)
            for update in updates:
                last_update_id = update["update_id"]
                if "message" in update:
                    handle_message(update["message"])
        except KeyboardInterrupt:
            print("\nБот остановлен.")
            break
        except Exception as e:
            print(f"Ошибка: {e}")
            time.sleep(3)


if __name__ == "__main__":
    main()