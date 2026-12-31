from django.contrib import admin

from .models import (Car, CarModel, Client, Employee, Order, OrderPart,
                     OrderService, Part, Position, Service)


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "position", "phone", "hire_date")
    search_fields = ("last_name", "first_name", "phone")
    list_filter = ("position",)


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "phone", "email")
    search_fields = ("last_name", "first_name", "phone", "email")


@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    list_display = ("brand", "name")
    search_fields = ("brand", "name")
    list_filter = ("brand",)


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("plate_number", "model", "client", "vin", "production_year")
    search_fields = ("plate_number", "vin", "client__last_name")
    list_filter = ("model__brand",)
    autocomplete_fields = ("client", "model")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "price")
    search_fields = ("name",)


@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
    list_display = ("name", "article", "price", "stock_quantity")
    search_fields = ("name", "article")


class OrderServiceInline(admin.TabularInline):
    model = OrderService
    extra = 1
    autocomplete_fields = ("service", "employee")


class OrderPartInline(admin.TabularInline):
    model = OrderPart
    extra = 1
    autocomplete_fields = ("part",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "car", "employee", "date_received",
                    "date_completed", "status")
    search_fields = ("car__plate_number", "car__client__last_name",
                     "description")
    list_filter = ("status", "date_received", "employee")
    autocomplete_fields = ("car", "employee")
    inlines = (OrderServiceInline, OrderPartInline)

admin.site.site_url = "/reports/"