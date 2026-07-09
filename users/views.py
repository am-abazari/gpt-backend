from django.contrib.auth import get_user_model
from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import LinkedAccount
from .serializers import (
    AccountLinkRequestSerializer,
    LinkedAccountSerializer,
    LoginSerializer,
    RegisterSerializer,
    SwitchAccountSerializer,
    UserProfileSerializer,
)

User = get_user_model()


@extend_schema(
    tags=['Auth'],
    examples=[
        OpenApiExample(
            'Register example',
            value={
                'username': 'ali_rezaei',
                'email': 'ali@example.com',
                'password': 'StrongPass123',
                'first_name': 'Ali',
                'last_name': 'Rezaei',
            },
            request_only=True,
        ),
    ],
)
class RegisterView(generics.CreateAPIView):
    """Register a new user with username/email + password."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                'user': UserProfileSerializer(user).data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema(
    tags=['Auth'],
    request=LoginSerializer,
    responses={200: UserProfileSerializer},
    examples=[
        OpenApiExample(
            'Login with username',
            value={'username': 'ali_rezaei', 'password': 'StrongPass123'},
            request_only=True,
        ),
        OpenApiExample(
            'Login response',
            value={
                'access': 'eyJhbGciOi...',
                'refresh': 'eyJhbGciOi...',
                'user': {'id': 1, 'username': 'ali_rezaei', 'subscription_type': 'free'},
            },
            response_only=True,
        ),
    ],
)
class LoginView(APIView):
    """Login using username or email + password, returns JWT tokens."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        tokens = serializer.get_tokens(user)
        return Response(
            {**tokens, 'user': UserProfileSerializer(user).data},
            status=status.HTTP_200_OK,
        )


@extend_schema(tags=['Auth'])
class ProfileView(generics.RetrieveUpdateAPIView):
    """View or edit the authenticated user's profile."""

    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


@extend_schema(
    tags=['Auth - Account Linking'],
    request=AccountLinkRequestSerializer,
    responses=LinkedAccountSerializer,
    examples=[
        OpenApiExample(
            'Link by username',
            value={'username': 'second_account', 'password': 'SecondPass123'},
            request_only=True,
        ),
    ],
)
class AccountLinkView(APIView):
    """Link another account to the current one after verifying its
    credentials, enabling password-less switching later on."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AccountLinkRequestSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        target_user = serializer.validated_data['target_user']

        link, created = LinkedAccount.objects.get_or_create(
            owner=request.user, linked_user=target_user
        )
        return Response(
            LinkedAccountSerializer(link).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


@extend_schema(tags=['Auth - Account Linking'])
class LinkedAccountsListView(generics.ListAPIView):
    """List accounts linked to the currently authenticated user."""

    serializer_class = LinkedAccountSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LinkedAccount.objects.filter(owner=self.request.user).select_related('linked_user')


@extend_schema(
    tags=['Auth - Account Linking'],
    request=SwitchAccountSerializer,
    responses={200: UserProfileSerializer},
    examples=[
        OpenApiExample('Switch by username', value={'username': 'second_account'}, request_only=True),
    ],
)
class SwitchAccountView(APIView):
    """Switch into a previously linked account and receive fresh JWT
    tokens for it, without needing to re-enter its password."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = SwitchAccountSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        target_user = serializer.validated_data['target_user']

        refresh = RefreshToken.for_user(target_user)
        return Response(
            {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': UserProfileSerializer(target_user).data,
            }
        )
