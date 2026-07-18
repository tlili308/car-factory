from rest_framework import generics, status, permissions, serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.accounts.permissions import IsAdminUser, IsClientUser
from .models import Review
from .serializers import ReviewSerializer


class ReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer

    def get_permissions(self):
        # Lecture publique ; seul un client peut publier un avis
        if self.request.method == 'POST':
            return [IsClientUser()]
        return [permissions.AllowAny()]

    def get_queryset(self):
        qs = Review.objects.select_related('client', 'car').filter(is_approved=True)
        car_id = self.request.query_params.get('car')
        if car_id:
            qs = qs.filter(car_id=car_id)
        return qs

    def perform_create(self, serializer):
        # Un avis ne peut porter que sur un bien/service réellement utilisé par le client
        user = self.request.user
        car = serializer.validated_data.get('car')
        repair = serializer.validated_data.get('repair')
        if car is not None:
            from apps.orders.models import OrderItem
            from apps.rentals.models import Rental
            used = (
                OrderItem.objects.filter(order__client=user, car=car).exists()
                or Rental.objects.filter(client=user, car=car).exists()
            )
            if not used:
                raise serializers.ValidationError(
                    {'car': "Vous ne pouvez évaluer qu'une voiture que vous avez achetée ou louée."}
                )
        if repair is not None and repair.client_id != user.id:
            raise serializers.ValidationError(
                {'repair': "Vous ne pouvez évaluer qu'une réparation qui vous concerne."}
            )
        serializer.save()


class ReviewDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAdminUser]


class ApproveReviewView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        review = Review.objects.get(pk=pk)
        review.is_approved = not review.is_approved
        review.save()
        return Response({'approved': review.is_approved})


class FeaturedReviewsView(generics.ListAPIView):
    queryset = Review.objects.filter(is_approved=True, is_featured=True).select_related('client')[:6]
    serializer_class = ReviewSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class MyReviewsView(generics.ListAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Review.objects.filter(client=self.request.user)
