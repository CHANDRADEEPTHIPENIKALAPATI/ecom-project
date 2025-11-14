from django.contrib import admin
from .models import Category, Plant, Cart, CartItem, Order, OrderItem
from django import forms

# Custom admin form
class OrderAdminForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = '__all__'

class OrderAdmin(admin.ModelAdmin):
    form = OrderAdminForm
    list_display = ('id', 'user', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__username',)

# Register models
admin.site.register(Category)
admin.site.register(Plant)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Order, OrderAdmin)  # Use custom OrderAdmin
admin.site.register(OrderItem)
