"""Проверки ответа API по OpenAPI с автоматической генерацией запросов."""

import schemathesis

from app import app

# Загружаем ту же OpenAPI-схему напрямую из приложения FastAPI.
# ASGI-тесты работают без отдельно запущенного HTTP-сервера.
schema = schemathesis.openapi.from_asgi("/openapi.json", app)


# Schemathesis создаёт тест для каждой операции из схемы.
@schema.parametrize()
def test_api(case):
    # Выполняем сгенерированный запрос и проверяем фактический ответ.
    case.call_and_validate()
