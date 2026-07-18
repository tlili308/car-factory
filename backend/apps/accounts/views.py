from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import update_session_auth_hash
from .models import User
from .serializers import (
    UserSerializer, RegisterSerializer, CustomTokenObtainPairSerializer,
    ChangePasswordSerializer, ProfileUpdateSerializer
)
from .permissions import IsAdminUser, IsOwnerOrAdmin


class CustomTokenObtainPairView(TokenObtainPairView):
    """Login avec JWT enrichi"""
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            # Add user data to response
            from rest_framework_simplejwt.tokens import AccessToken
            token = AccessToken(response.data['access'])
            user = User.objects.get(id=token['user_id'])
            user_data = UserSerializer(user, context={'request': request}).data
            # Django superusers/staff are always treated as admin in the frontend
            if user.is_superuser or user.is_staff:
                user_data['role'] = 'admin'
            response.data['user'] = user_data
        return response


class RegisterView(generics.CreateAPIView):
    """Inscription d'un nouveau client"""
    queryset = User.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': 'Compte créé avec succès.',
            'user': UserSerializer(user, context={'request': request}).data,
            'tokens': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            }
        }, status=status.HTTP_201_CREATED)


class LogoutView(APIView):
    """Déconnexion avec blacklist du refresh token"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Déconnecté avec succès.'})
        except Exception:
            return Response({'error': 'Token invalide.'}, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(generics.RetrieveUpdateAPIView):
    """Profil de l'utilisateur connecté"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ProfileUpdateSerializer

    def get_object(self):
        return self.request.user

    def get(self, request, *args, **kwargs):
        serializer = UserSerializer(request.user, context={'request': request})
        return Response(serializer.data)


class ChangePasswordView(APIView):
    """Changement de mot de passe"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response({'error': 'Ancien mot de passe incorrect.'}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        update_session_auth_hash(request, user)
        return Response({'message': 'Mot de passe modifié avec succès.'})


# Admin views
class UserListView(generics.ListAPIView):
    """Liste des utilisateurs (Admin)"""
    queryset = User.objects.all().order_by('-created_at')
    permission_classes = [IsAdminUser]
    serializer_class = UserSerializer
    filterset_fields = ['role', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Détail/Modification/Suppression d'un utilisateur (Admin)"""
    queryset = User.objects.all()
    permission_classes = [IsAdminUser]
    serializer_class = UserSerializer


class UserStatsView(APIView):
    """Statistiques utilisateurs (Admin)"""
    permission_classes = [IsAdminUser]

    def get(self, request):
        from django.utils import timezone
        from datetime import timedelta
        now = timezone.now()
        return Response({
            'total': User.objects.count(),
            'clients': User.objects.filter(role=User.Role.CLIENT).count(),
            'employees': User.objects.filter(role=User.Role.EMPLOYEE).count(),
            'admins': User.objects.filter(role=User.Role.ADMIN).count(),
            'new_this_month': User.objects.filter(created_at__gte=now - timedelta(days=30)).count(),
            'active': User.objects.filter(is_active=True).count(),
        })
