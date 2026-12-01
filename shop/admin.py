from django.contrib import admin
from .models import Profile, Category, Product, Order, OrderItem, Review

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone")
    list_filter = ("role",)
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "stock", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name", "flavor")
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "total", "status", "delivery_person", "created_at")
    list_filter = ("status", "payment_method")
    inlines = [OrderItemInline]
admin.site.register(Review)
