import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from core.encryption import decrypt_data, mask_data

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    
    # These fields will store encrypted strings
    full_name = models.TextField(blank=True, default='')
    dob = models.TextField(blank=True, default='')
    mobile = models.TextField(blank=True, default='')

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'users'

    def get_decrypted_name(self):
        return decrypt_data(self.full_name)
    
    def get_decrypted_dob(self):
        return decrypt_data(self.dob)
    
    def get_decrypted_mobile(self):
        return decrypt_data(self.mobile)

    def get_masked_mobile(self):
        return mask_data(self.get_decrypted_mobile())

    def get_masked_name(self):
        name = self.get_decrypted_name()
        if not name:
            return ''
        parts = name.split()
        return parts[0][0].upper() + '*' * (len(parts[0]) - 1) + (
            ' ' + ' '.join(p[0] + '*' * (len(p) - 1) for p in parts[1:]) if len(parts) > 1 else ''
        )

    def __str__(self):
        return self.email
