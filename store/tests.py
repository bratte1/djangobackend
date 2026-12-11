from unittest.mock import patch

from django.conf import settings
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Cart, Category, Product, Product_cart, User


class OrderCheckoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="customer@example.com",
            password="test-password",
            name="Test Customer",
            phone="1234567890",
        )
        category = Category.objects.create(name="Test category")
        product = Product.objects.create(
            name="Test product",
            price="12.50",
            category=category,
            image="test-product.jpg",
            quantity=2,
        )
        cart = Cart.objects.create(user=self.user)
        Product_cart.objects.create(
            product=product,
            cart=cart,
            quantity=1,
            size=product.defaultSize,
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_checkout_uses_configured_frontend_domain_for_payment_redirect(self):
        with patch("store.views.requests.post") as payment_request:
            payment_request.return_value.json.return_value = {
                "status": "success",
                "data": {"link": "https://payments.example.com/checkout"},
            }
            response = self.client.post("/store/checkout/", {}, format="json")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            payment_request.call_args.kwargs["json"]["redirect_url"],
            f"{settings.FRONTEND_DOMAIN}/verify",
        )
