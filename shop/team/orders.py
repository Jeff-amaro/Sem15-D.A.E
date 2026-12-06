"""Team orders (tasks 2 and 3): server-side pricing and owner-only access."""
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.models import Order, OrderItem, Product
from shop.serializers import order_dict


class OrderListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(owner=request.user).prefetch_related("items").order_by("id")
        return Response([order_dict(o) for o in orders])

    def post(self, request):
        """Create an order. The client only supplies product ids and quantities."""
        raw_items = request.data.get("items")
        if not isinstance(raw_items, list) or not raw_items:
            raise ValidationError({"items": "must be a non-empty list"})

        with transaction.atomic():
            order = Order.objects.create(owner=request.user)
            total = Decimal("0")
            for raw_item in raw_items:
                if not isinstance(raw_item, dict):
                    raise ValidationError({"items": "each item must be an object"})
                product_id = raw_item.get("product")
                quantity = raw_item.get("quantity")
                if not isinstance(product_id, int) or isinstance(product_id, bool):
                    raise ValidationError({"items": "product must be an integer id"})
                if not isinstance(quantity, int) or isinstance(quantity, bool) or not 1 <= quantity <= 20:
                    raise ValidationError({"items": "quantity must be an integer between 1 and 20"})

                product = (
                    Product.objects.select_for_update()
                    .filter(pk=product_id, is_active=True)
                    .first()
                )
                if product is None:
                    raise ValidationError({"items": "product does not exist or is retired"})
                if product.stock < quantity:
                    raise ValidationError({"items": f"not enough stock for '{product.name}'"})

                unit_price = product.price
                OrderItem.objects.create(
                    order=order, product=product, quantity=quantity, unit_price=unit_price
                )
                product.stock -= quantity
                product.save(update_fields=["stock"])
                total += unit_price * quantity

            order.total = total
            order.save(update_fields=["total"])

        return Response(order_dict(order), status=201)


class OrderDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        """Return the order only to its owner; another user's order is a 404."""
        order = get_object_or_404(
            Order.objects.prefetch_related("items"), pk=pk, owner=request.user
        )
        return Response(order_dict(order))
