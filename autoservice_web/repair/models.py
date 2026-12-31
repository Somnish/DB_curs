from django.db import models

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Position(models.Model):
    name = models.CharField("Назва", unique=True, max_length=50)

    class Meta:
        managed = False
        db_table = "positions"
        verbose_name = "Посада"
        verbose_name_plural = "Посади"

    def __str__(self):
        return self.name


class Employee(models.Model):
    position = models.ForeignKey(Position, models.PROTECT, verbose_name="Посада")
    last_name = models.CharField("Прізвище", max_length=50)
    first_name = models.CharField("Ім'я", max_length=50)
    phone = models.CharField("Телефон", unique=True, max_length=20)
    hire_date = models.DateField("Дата прийняття")

    class Meta:
        managed = False
        db_table = "employees"
        verbose_name = "Працівник"
        verbose_name_plural = "Працівники"

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Client(models.Model):
    last_name = models.CharField("Прізвище", max_length=50)
    first_name = models.CharField("Ім'я", max_length=50)
    phone = models.CharField("Телефон", unique=True, max_length=20)
    email = models.EmailField("Email", max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "clients"
        verbose_name = "Клієнт"
        verbose_name_plural = "Клієнти"

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class CarModel(models.Model):
    brand = models.CharField("Марка", max_length=50)
    name = models.CharField("Модель", max_length=50)

    class Meta:
        managed = False
        db_table = "car_models"
        unique_together = (("brand", "name"),)
        verbose_name = "Модель авто"
        verbose_name_plural = "Моделі авто"

    def __str__(self):
        return f"{self.brand} {self.name}"


class Car(models.Model):
    client = models.ForeignKey(Client, models.PROTECT, verbose_name="Клієнт")
    model = models.ForeignKey(CarModel, models.PROTECT, verbose_name="Модель")
    plate_number = models.CharField("Номерний знак", unique=True, max_length=10)
    vin = models.CharField("VIN", unique=True, max_length=17)
    production_year = models.SmallIntegerField("Рік випуску", blank=True, null=True)

    class Meta:
        managed = False
        db_table = "cars"
        verbose_name = "Автомобіль"
        verbose_name_plural = "Автомобілі"

    def __str__(self):
        return f"{self.plate_number} ({self.model})"


class Service(models.Model):
    name = models.CharField("Назва", unique=True, max_length=100)
    price = models.DecimalField("Ціна", max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0)])

    class Meta:
        managed = False
        db_table = "services"
        verbose_name = "Послуга"
        verbose_name_plural = "Послуги"

    def __str__(self):
        return self.name


class Part(models.Model):
    name = models.CharField("Назва", max_length=100)
    article = models.CharField("Артикул", unique=True, max_length=30)
    price = models.DecimalField("Ціна", max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0)])
    stock_quantity = models.IntegerField("Залишок",
                                         validators=[MinValueValidator(0)])

    class Meta:
        managed = False
        db_table = "parts"
        verbose_name = "Запчастина"
        verbose_name_plural = "Запчастини"

    def __str__(self):
        return f"{self.name} ({self.article})"


class Order(models.Model):
    class Status(models.TextChoices):
        ACCEPTED = "прийнято", "Прийнято"
        IN_PROGRESS = "в роботі", "В роботі"
        WAITING_PARTS = "очікує запчастини", "Очікує запчастини"
        DONE = "виконано", "Виконано"
        ISSUED = "видано", "Видано"
        CANCELLED = "скасовано", "Скасовано"

    car = models.ForeignKey(Car, models.PROTECT, verbose_name="Автомобіль")
    employee = models.ForeignKey(Employee, models.PROTECT, verbose_name="Працівник")
    date_received = models.DateField("Дата прийняття")
    date_completed = models.DateField("Дата виконання", blank=True, null=True)
    mileage = models.IntegerField("Пробіг", validators=[MinValueValidator(0)])
    description = models.CharField("Опис", max_length=500)
    status = models.CharField("Статус", max_length=17,
                              choices=Status.choices, default=Status.ACCEPTED)

    class Meta:
        managed = False
        db_table = "orders"
        verbose_name = "Замовлення"
        verbose_name_plural = "Замовлення"

    def __str__(self):
        return f"Замовлення №{self.pk}"

    def clean(self):
        if (self.date_received and self.date_completed
                and self.date_completed < self.date_received):
            raise ValidationError({
                "date_completed": "Дата виконання не може бути раніше дати прийняття."
            })


class OrderService(models.Model):
    order = models.ForeignKey(Order, models.CASCADE, verbose_name="Замовлення")
    service = models.ForeignKey(Service, models.PROTECT, verbose_name="Послуга")
    employee = models.ForeignKey(Employee, models.PROTECT, verbose_name="Виконавець")
    quantity = models.IntegerField("Кількість", validators=[MinValueValidator(1)])
    price = models.DecimalField("Ціна", max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0)])

    class Meta:
        managed = False
        db_table = "order_services"
        unique_together = (("order", "service"),)
        verbose_name = "Послуга в замовленні"
        verbose_name_plural = "Послуги в замовленні"

    def __str__(self):
        return f"{self.service} × {self.quantity}"


class OrderPart(models.Model):
    order = models.ForeignKey(Order, models.CASCADE, verbose_name="Замовлення")
    part = models.ForeignKey(Part, models.PROTECT, verbose_name="Запчастина")
    quantity = models.IntegerField("Кількість", validators=[MinValueValidator(1)])
    price = models.DecimalField("Ціна", max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0)])

    class Meta:
        managed = False
        db_table = "order_parts"
        unique_together = (("order", "part"),)
        verbose_name = "Запчастина в замовленні"
        verbose_name_plural = "Запчастини в замовленні"

    def __str__(self):
        return f"{self.part} × {self.quantity}"
