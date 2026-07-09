from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import LinkedAccount, User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'first_name', 'last_name')

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    """Accepts either `username` or `email` together with `password`."""

    username = serializers.CharField(required=False)
    email = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        email = attrs.get('email')
        password = attrs.get('password')

        if not username and not email:
            raise serializers.ValidationError('username or email is required.')

        if not username and email:
            try:
                username = User.objects.get(email=email).username
            except User.DoesNotExist:
                raise serializers.ValidationError('Invalid credentials.')

        user = authenticate(username=username, password=password)
        if user is None:
            raise serializers.ValidationError('Invalid credentials.')
        if not user.is_active:
            raise serializers.ValidationError('User account is disabled.')

        attrs['user'] = user
        return attrs

    def get_tokens(self, user):
        refresh = RefreshToken.for_user(user)
        return {'refresh': str(refresh), 'access': str(refresh.access_token)}


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name',
            'subscription_type', 'date_joined',
        )
        read_only_fields = ('id', 'username', 'email', 'subscription_type', 'date_joined')


class AccountLinkRequestSerializer(serializers.Serializer):
    """Payload used to link a second account to the currently authenticated
    user. Requires the second account's credentials to prove ownership.
    """

    username = serializers.CharField(required=False)
    email = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get('username')
        email = attrs.get('email')
        password = attrs.get('password')

        if not username and not email:
            raise serializers.ValidationError('username or email is required.')

        if not username and email:
            try:
                username = User.objects.get(email=email).username
            except User.DoesNotExist:
                raise serializers.ValidationError('Invalid credentials.')

        target_user = authenticate(username=username, password=password)
        if target_user is None:
            raise serializers.ValidationError('Invalid credentials for the account to link.')

        request_user = self.context['request'].user
        if target_user.id == request_user.id:
            raise serializers.ValidationError('Cannot link an account to itself.')

        attrs['target_user'] = target_user
        return attrs


class LinkedAccountSerializer(serializers.ModelSerializer):
    linked_user = UserProfileSerializer(read_only=True)

    class Meta:
        model = LinkedAccount
        fields = ('id', 'linked_user', 'created_at')


class SwitchAccountSerializer(serializers.Serializer):
    """Identify which linked account to switch into."""

    user_id = serializers.IntegerField(required=False)
    username = serializers.CharField(required=False)

    def validate(self, attrs):
        request_user = self.context['request'].user
        user_id = attrs.get('user_id')
        username = attrs.get('username')

        if not user_id and not username:
            raise serializers.ValidationError('user_id or username is required.')

        qs = LinkedAccount.objects.filter(owner=request_user)
        if user_id:
            link = qs.filter(linked_user_id=user_id).first()
        else:
            link = qs.filter(linked_user__username=username).first()

        if link is None:
            raise serializers.ValidationError('This account is not linked to your account.')

        attrs['target_user'] = link.linked_user
        return attrs
