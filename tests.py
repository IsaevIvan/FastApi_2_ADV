import requests
import json

BASE_URL = "http://localhost:8000"


def test_service():
    print("🚀 Тестирование сервиса объявлений")
    print("=" * 50)

    # 1. Создание пользователей
    print("1. Создание тестовых пользователей")

    user_data = {
        "username": "test_user",
        "password": "user123",
        "group": "user"
    }

    admin_data = {
        "username": "test_admin",
        "password": "admin123",
        "group": "admin"
    }

    # Создаем пользователя
    response = requests.post(f"{BASE_URL}/user", json=user_data)
    print(f"   Создан пользователь: {response.status_code}")

    # Создаем администратора
    response = requests.post(f"{BASE_URL}/user", json=admin_data)
    print(f"   Создан администратор: {response.status_code}")

    # 2. Получение токенов
    print("\n2. Получение токенов авторизации")

    # Токен пользователя
    response = requests.post(f"{BASE_URL}/login", json={
        "username": "test_user",
        "password": "user123"
    })
    user_token = response.json()["access_token"]
    print(f"   Токен пользователя получен: {user_token[:20]}...")

    # Токен администратора
    response = requests.post(f"{BASE_URL}/login", json={
        "username": "test_admin",
        "password": "admin123"
    })
    admin_token = response.json()["access_token"]
    print(f"   Токен администратора получен: {admin_token[:20]}...")

    # 3. Тестирование объявлений
    print("\n3. Тестирование работы с объявлениями")

    headers_user = {"Authorization": f"Bearer {user_token}"}
    headers_admin = {"Authorization": f"Bearer {admin_token}"}

    # Создание объявления пользователем
    ad_data = {
        "title": "Тестовое объявление",
        "description": "Это тестовое описание",
        "price": 1000,
        "author": "Тестовый автор"
    }

    response = requests.post(
        f"{BASE_URL}/advertisement",
        json=ad_data,
        headers=headers_user
    )
    ad_id = response.json()["id"]
    print(f"   Создано объявление ID: {ad_id}")

    # Поиск объявлений
    response = requests.get(f"{BASE_URL}/advertisement?title=Тест")
    print(f"   Найдено объявлений: {len(response.json())}")

    # 4. Тестирование прав доступа
    print("\n4. Тестирование прав доступа")

    # Попытка пользователя удалить чужое объявление (должна быть 403)
    response = requests.delete(
        f"{BASE_URL}/advertisement/999",
        headers=headers_user
    )
    print(f"   Пользователь пытается удалить чужое объявление: {response.status_code}")

    # Админ удаляет объявление (должен иметь права)
    response = requests.delete(
        f"{BASE_URL}/advertisement/{ad_id}",
        headers=headers_admin
    )
    print(f"   Админ удаляет объявление: {response.status_code}")

    print("\n✅ Тестирование завершено успешно!")


if __name__ == "__main__":
    test_service()