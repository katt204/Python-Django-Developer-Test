from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("role", "admin")
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("role") != "admin":
            raise ValueError("Superuser must have role=admin")

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser):
    ROLE_CHOICES = [
        ("admin", "Admin"),
        ("rider", "Rider"),
        ("driver", "Driver"),
    ]

    id_user = models.AutoField(primary_key=True)

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
    )

    first_name = models.CharField(max_length=100)

    last_name = models.CharField(max_length=100)

    email = models.EmailField(
        unique=True,
        db_index=True,
    )

    phone_number = models.CharField(max_length=20)

    is_active = models.BooleanField(default=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name", "phone_number", "role"]

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.email

    @property
    def is_staff(self):
        return self.role == "admin"

    @property
    def is_superuser(self):
        return self.role == "admin"

    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return self.is_superuser
