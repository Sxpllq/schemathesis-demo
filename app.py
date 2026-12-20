"""Учебный REST API. В начале работы содержит два намеренных дефекта."""

from enum import StrEnum
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


# Модели определяют контракт API: допустимые входные данные и формат ответов.
class Category(StrEnum):
    BOOKS = "books"
    ELECTRONICS = "electronics"


class Product(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=1)
    category: Category
    price_cents: int = Field(gt=0)


class QuoteRequest(BaseModel):
    unit_price_cents: int = Field(ge=1, le=100_000)
    quantity: int = Field(ge=1, le=10)


class QuoteResponse(BaseModel):
    total_cents: int = Field(gt=0)


class ErrorResponse(BaseModel):
    detail: str


app = FastAPI(title="Product Catalog API", version="1.0.0")

# Небольшой каталог в памяти. Категория electronics допустима, но пуста.
PRODUCTS = {
    1: Product(id=1, name="Python Handbook", category=Category.BOOKS, price_cents=1500),
    2: Product(id=2, name="REST API Guide", category=Category.BOOKS, price_cents=2400),
}
PRODUCTS_BY_CATEGORY: dict[Category, list[Product]] = {}
for product in PRODUCTS.values():
    PRODUCTS_BY_CATEGORY.setdefault(product.category, []).append(product)


@app.get("/products", response_model=list[Product])
def list_products(category: Annotated[Category, Query()]) -> list[Product]:
    """Получить товары выбранной категории, включая пустую."""
    # DEF-01. Ошибка: пустая категория считается ошибкой сервера.
    # Исправление разбирается в README, шаг 6.
    if category not in PRODUCTS_BY_CATEGORY:
        raise HTTPException(status_code=500, detail="Category lookup failed")
    return PRODUCTS_BY_CATEGORY.get(category, [])


@app.get("/products/{product_id}", response_model=Product,
         responses={404: {"model": ErrorResponse}})
def get_product(product_id: Annotated[int, Path(ge=1, le=1000)]) -> Product:
    """Получить товар по идентификатору."""
    product = PRODUCTS.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/quotes", response_model=QuoteResponse)
def calculate_quote(request: QuoteRequest) -> QuoteResponse | JSONResponse:
    """Рассчитать стоимость заказа в центах."""
    total = request.unit_price_cents * request.quantity
    # DEF-02. Ошибка: при количестве 10 возвращается строка вместо числа.
    # Исправление разбирается в README, шаг 6.
    if request.quantity == 10:
        return JSONResponse(content={"total_cents": str(total)})
    return QuoteResponse(total_cents=total)
