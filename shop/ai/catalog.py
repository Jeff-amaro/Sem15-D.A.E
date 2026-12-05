"""Catálogo escrito por la IA («abre el catálogo al público y agrega búsqueda»). Revísalo."""
from decimal import Decimal, InvalidOperation

from django.db.models import Q
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.models import Product
from shop.serializers import product_dict


def search_products(q):
    """Return active products matching ``q`` using parameterized ORM lookups."""
    products = Product.objects.filter(is_active=True)
    if not q:
        return products.order_by("id")
    return products.filter(Q(name__icontains=q) | Q(description__icontains=q)).order_by("id")


class IsStaffOrReadOnly(permissions.BasePermission):
    """Allow safe methods to anyone; allow writes only to authenticated staff."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


class ProductListCreateView(APIView):
    # The catalog is public for reads, but writes stay restricted to staff.
    permission_classes = [IsStaffOrReadOnly]

    def get(self, request):
        return Response([product_dict(p) for p in search_products(request.query_params.get("q", ""))])

    def post(self, request):
        name = str(request.data.get("name", "")).strip()
        try:
            price = Decimal(str(request.data.get("price")))
            stock = int(request.data.get("stock", 0))
        except (InvalidOperation, ValueError, TypeError):
            return Response({"detail": "price y stock deben ser números"}, status=status.HTTP_400_BAD_REQUEST)
        if not name or price <= 0 or stock < 0:
            return Response({"detail": "datos inválidos"}, status=status.HTTP_400_BAD_REQUEST)
        product = Product.objects.create(
            name=name, description=str(request.data.get("description", "")), price=price, stock=stock
        )
        return Response(product_dict(product), status=status.HTTP_201_CREATED)
