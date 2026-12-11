from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import (
    Cart,
    Category,
    Order,
    OrderedProduct,
    Product,
    Product_cart,
    Receipt,
    User,
)


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    """Admin for the custom email-based user account.

    Extends Django's UserAdmin so passwords stay hashed: the change form
    shows a read-only hash and the dedicated "password" view handles resets.
    """

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("name", "username", "phone", "image")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_verified",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "created_at", "updated_at")}),
    )
    # email/name/phone are required by the model — without them the add form
    # would silently save blank values.
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "name",
                    "phone",
                    "username",
                    "usable_password",
                    "password1",
                    "password2",
                ),
            },
        ),
    )
    list_display = ("email", "name", "phone", "is_verified", "is_staff", "is_active")
    list_filter = ("is_verified", "is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("email", "name", "username")
    ordering = ("email",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "price",
        "category",
        "defaultSize",
        "new_hit",
        "quantity",
        "created_at",
    )
    list_filter = ("category", "new_hit", "defaultSize")
    search_fields = ("name",)
    date_hierarchy = "created_at"


class ProductCartInline(admin.TabularInline):
    model = Product_cart
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user")
    inlines = (ProductCartInline,)


@admin.register(Product_cart)
class ProductCartAdmin(admin.ModelAdmin):
    list_display = ("product", "cart", "quantity", "size", "created_at")
    list_filter = ("size",)
    search_fields = ("product__name", "cart__user__email")


class OrderedProductInline(admin.TabularInline):
    model = OrderedProduct
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user_email", "status", "total_price", "created_at")
    list_filter = ("status", "created_at")
    # user_email is a property — search through the real field instead
    search_fields = ("user__email", "user__name")
    inlines = (OrderedProductInline,)


@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "order",
        "user",
        "flw_transaction_id",
        "amount_paid",
        "currency",
        "status",
        "created_at",
    )
    list_filter = ("status", "currency")
    search_fields = ("flw_transaction_id", "tx_ref", "user__email")
