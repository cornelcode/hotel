from django.contrib import admin
from .models import Category, Meal, Order, OrderItem, Payment, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Meal)
class MealAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'featured')
    list_filter = ('category', 'featured')
    search_fields = ('name', 'description')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('meal', 'quantity', 'price')
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','name','email','total_price','status','timestamp')
    list_filter = ('status',)
    inlines = [OrderItemInline]
    search_fields = ('name','email','phone','address')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order','method','amount','status','created_at')
    list_filter = ('status','method')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('meal','user','rating','created_at')
    list_filter = ('rating',)
