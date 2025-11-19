from django.contrib import admin
from .models import Cart, CartItem, Order, OrderItem


# -------------------- CART --------------------
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'added_at')  # Only fields on Cart
    list_filter = ('added_at',)
    search_fields = ('user__email',)
    ordering = ('-added_at',)
    readonly_fields = ('added_at',)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity', 'total_price')
    readonly_fields = ('total_price',)
    search_fields = ('product__name', 'cart__user__email')
    list_filter = ('cart',)


# -------------------- ORDER --------------------
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('subtotal',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_amount', 'status', 'payment_method', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('user__email', 'id', 'razorpay_order_id')
    ordering = ('-created_at',)
    inlines = [OrderItemInline]
    readonly_fields = ('created_at',)

    fieldsets = (
        ('Customer Info', {
            'fields': ('user', 'first_name', 'last_name', 'email', 'phone', 'address', 'country')
        }),
        ('Order Details', {
            'fields': ('total_amount', 'status', 'payment_method', 'razorpay_order_id', 'order_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
        }),
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'price', 'subtotal')
    readonly_fields = ('subtotal',)
    search_fields = ('product__name', 'order__id')
    list_filter = ('order',)
