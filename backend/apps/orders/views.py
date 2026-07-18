from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from apps.accounts.permissions import IsAdminUser, IsEmployeeOrAdmin, IsClientUser
from .models import Order, OrderItem, Cart, CartItem
from .serializers import (
    OrderSerializer, CartSerializer, AddToCartSerializer, CheckoutSerializer
)


class CartView(APIView):
    """Panier de l'utilisateur — réservé aux clients (le personnel ne fait pas d'achats)"""
    permission_classes = [IsClientUser]

    def get(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return Response(CartSerializer(cart).data)

    def post(self, request):
        """Ajouter un article au panier"""
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        cart, _ = Cart.objects.get_or_create(user=request.user)
        item_type = data['item_type']
        item_id = data['item_id']
        quantity = data['quantity']

        # Une voiture est un bien unique : quantité toujours = 1
        if item_type == 'car':
            quantity = 1

        kwargs = {'cart': cart, 'item_type': item_type}
        if item_type == 'car':
            kwargs['car_id'] = item_id
        elif item_type == 'accessory':
            kwargs['accessory_id'] = item_id
        elif item_type == 'part':
            kwargs['part_id'] = item_id

        cart_item, created = CartItem.objects.get_or_create(**kwargs)
        if item_type == 'car':
            cart_item.quantity = 1
        elif not created:
            cart_item.quantity += quantity
        else:
            cart_item.quantity = quantity
        cart_item.save()

        return Response(CartSerializer(cart).data)

    def delete(self, request):
        """Vider le panier"""
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart.cart_items.all().delete()
        return Response({'message': 'Panier vidé.'})


class CartItemUpdateView(APIView):
    permission_classes = [IsClientUser]

    def patch(self, request, item_id):
        cart = Cart.objects.get(user=request.user)
        item = CartItem.objects.get(pk=item_id, cart=cart)
        quantity = request.data.get('quantity', 1)
        if quantity <= 0:
            item.delete()
            return Response({'message': 'Article supprimé.'})
        # Une voiture reste en quantité 1
        item.quantity = 1 if item.item_type == 'car' else quantity
        item.save()
        return Response(CartSerializer(cart).data)

    def delete(self, request, item_id):
        cart = Cart.objects.get(user=request.user)
        CartItem.objects.filter(pk=item_id, cart=cart).delete()
        return Response(CartSerializer(cart).data)


class CheckoutView(APIView):
    """Valider le panier et créer la commande — réservé aux clients"""
    permission_classes = [IsClientUser]

    @transaction.atomic
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        cart = Cart.objects.prefetch_related('cart_items').get(user=request.user)
        if not cart.cart_items.exists():
            return Response({'error': 'Le panier est vide.'}, status=status.HTTP_400_BAD_REQUEST)

        # Détermine le type de commande selon le contenu du panier
        item_types = set(cart.cart_items.values_list('item_type', flat=True))
        if item_types == {'car'}:
            order_type = Order.OrderType.CAR_PURCHASE
        elif item_types == {'accessory'}:
            order_type = Order.OrderType.ACCESSORY
        elif item_types == {'part'}:
            order_type = Order.OrderType.PARTS
        else:
            order_type = Order.OrderType.MIXED

        order = Order.objects.create(
            client=request.user,
            order_type=order_type,
            shipping_address=data['shipping_address'],
            shipping_city=data['shipping_city'],
            shipping_postal_code=data['shipping_postal_code'],
            shipping_country=data['shipping_country'],
            notes=data.get('notes', ''),
        )

        for cart_item in cart.cart_items.all():
            OrderItem.objects.create(
                order=order,
                item_type=cart_item.item_type,
                car=cart_item.car,
                accessory=cart_item.accessory,
                part=cart_item.part,
                name=self._get_item_name(cart_item),
                quantity=cart_item.quantity,
                unit_price=cart_item.unit_price,
            )

        order.calculate_totals()
        order.save()
        cart.cart_items.all().delete()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    def _get_item_name(self, cart_item):
        if cart_item.car:
            return str(cart_item.car)
        if cart_item.accessory:
            return cart_item.accessory.name
        if cart_item.part:
            return cart_item.part.name
        return ''


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['status', 'order_type']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        qs = Order.objects.select_related('client').prefetch_related('items')
        if user.role in ('admin', 'employee'):
            return qs.all()
        return qs.filter(client=user)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'employee'):
            return Order.objects.all()
        return Order.objects.filter(client=user)


class UpdateOrderStatusView(APIView):
    # Les employés préparent/expédient les commandes : ils peuvent changer le statut.
    permission_classes = [IsEmployeeOrAdmin]

    def post(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Commande introuvable.'}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get('status')
        if new_status not in dict(Order.Status.choices):
            return Response({'error': 'Statut invalide.'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = new_status
        notes = request.data.get('notes')
        if notes:
            order.notes = notes
        order.save()
        return Response({'message': 'Statut mis à jour.', 'status': new_status})


class CancelOrderView(APIView):
    """Permet au client propriétaire (ou à un admin) d'annuler une commande
    tant qu'elle n'a pas été expédiée."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Commande introuvable.'}, status=status.HTTP_404_NOT_FOUND)

        user = request.user
        if user.role != 'admin' and order.client != user:
            return Response({'error': 'Non autorisé.'}, status=status.HTTP_403_FORBIDDEN)
        if order.status in ('shipped', 'delivered', 'cancelled', 'refunded'):
            return Response({'error': "Cette commande ne peut plus être annulée."},
                            status=status.HTTP_400_BAD_REQUEST)
        order.status = Order.Status.CANCELLED
        order.save(update_fields=['status', 'updated_at'])
        return Response({'message': 'Commande annulée.'})


class OrderStatsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from django.db.models import Sum, Count
        from django.utils import timezone
        from datetime import timedelta

        now = timezone.now()
        month_ago = now - timedelta(days=30)

        return Response({
            'total_orders': Order.objects.count(),
            'pending': Order.objects.filter(status='pending').count(),
            'confirmed': Order.objects.filter(status='confirmed').count(),
            'total_revenue': Order.objects.filter(
                status__in=['confirmed', 'delivered']
            ).aggregate(total=Sum('total'))['total'] or 0,
            'monthly_revenue': Order.objects.filter(
                status__in=['confirmed', 'delivered'],
                created_at__gte=month_ago,
            ).aggregate(total=Sum('total'))['total'] or 0,
            'monthly_orders': Order.objects.filter(created_at__gte=month_ago).count(),
        })
