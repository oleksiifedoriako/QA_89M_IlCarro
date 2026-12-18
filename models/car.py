"""Модель данных автомобиля для формы "Let the car work" (HW 17.12.2026).

По аналогии с models/contact.py в PhoneBook: тест работает с одним объектом Car,
а не с восемью отдельными переменными. Page Object сам раскладывает поля по форме.
"""
import uuid
from dataclasses import dataclass


@dataclass
class Car:
    # @dataclass сам создаёт __init__, __repr__ и __eq__ по списку полей
    location: str      # город; выбирается из подсказок Google Places
    manufacture: str   # поле "Manufacture" (id="make")
    model: str
    year: str          # 0 .. текущий год
    fuel: str          # value из <select id="fuel">: Diesel, Petrol, Hybrid, Electric, Gas
    seats: str         # 2 .. 20
    car_class: str     # поле "Car class" (id="class")
    serial_number: str  # "Car registration number": обязательно, не длиннее 15 символов
    price: str         # цена за день: 0 .. 1000
    about: str = ""    # необязательное поле


def unique_serial_number():
    """Уникальный номер машины: 'QA-' + 10 hex-символов = 13 символов (< 15).

    Номер - ключ машины на сайте (по нему открывается /car/<номер>), поэтому
    каждый запуск теста должен создавать новый, иначе второй запуск упадёт
    на "такая машина уже есть".
    """
    return "QA-" + uuid.uuid4().hex[:10].upper()


def valid_car(**overrides):
    """Машина с корректными тестовыми данными. Любое поле можно переопределить:
    valid_car(seats="1") - для негативных проверок.
    """
    data = dict(
        location="Tel Aviv",
        manufacture="Mazda",
        model="3",
        year="2020",
        fuel="Petrol",
        seats="5",
        car_class="C",
        serial_number=unique_serial_number(),
        price="50",
        about="Test car created by an automated test",
    )
    data.update(overrides)
    return Car(**data)
