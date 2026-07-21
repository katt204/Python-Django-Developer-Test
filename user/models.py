from django.db import models


class User(models.Model):
    ROLE_CHOICES = [
        ("admin", "Admin"),
        ("rider", "Rider"),
        ("driver", "Driver"),
    ]

    id_user = models.AutoField(primary_key=True)

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    first_name = models.CharField(max_length=100)

    last_name = models.CharField(max_length=100)

    email = models.EmailField(
        unique=True,
        db_index=True
    )

    phone_number = models.CharField(
        max_length=20
    )


    class Meta:
        db_table = "users"


    def __str__(self):
        return self.email