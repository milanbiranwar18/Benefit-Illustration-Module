import re
from datetime import date
from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User
from core.encryption import encrypt_data

class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)
    full_name = serializers.CharField(max_length=150)
    dob = serializers.DateField()
    mobile = serializers.CharField(max_length=10)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return value

    def validate_mobile(self, value):
        if not re.fullmatch(r'[6-9]\d{9}', value):
            raise serializers.ValidationError('Enter a valid 10-digit Indian mobile number.')
        return value

    def validate_dob(self, value):
        today = date.today()
        if value >= today:
            raise serializers.ValidationError('Date of birth must be in the past.')
        age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
        if age < 18:
            raise serializers.ValidationError('User must be at least 18 years old.')
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password2': 'Passwords do not match.'})
        return attrs

    def create(self, validated_data):
        # Encrypt sensitive fields before saving
        encrypted_name = encrypt_data(validated_data['full_name'])
        encrypted_dob = encrypt_data(str(validated_data['dob']))
        encrypted_mobile = encrypt_data(validated_data['mobile'])

        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            full_name=encrypted_name,
            dob=encrypted_dob,
            mobile=encrypted_mobile
        )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs['email'], password=attrs['password'])
        if not user:
            raise serializers.ValidationError('Invalid email or password.')
        if not user.is_active:
            raise serializers.ValidationError('This account has been deactivated.')
        attrs['user'] = user
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    mobile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'email', 'name', 'mobile', 'date_joined')

    def get_name(self, obj):
        return obj.get_decrypted_name()

    def get_mobile(self, obj):
        return obj.get_decrypted_mobile()
