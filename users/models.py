from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    YEAR_CHOICES = [
        (1, '1st'),
        (2, '2nd'),
        (3, '3rd'),
        (4, '4th'),
    ]

    full_name = models.CharField(max_length=150, blank=True)
    contact_number = models.CharField(max_length=20, blank=True)
    year_of_study = models.PositiveSmallIntegerField(choices=YEAR_CHOICES, null=True, blank=True)

    def __str__(self) -> str:
        return self.username

# Create your models here.
