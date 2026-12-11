from django.db import models
from django.core.validators import RegexValidator


class customers(models.Model):
    name = models.CharField(max_length=50)
    email = models.EmailField(max_length=100, unique=True)

    phone = models.CharField(
        max_length=10,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^[0-9]{10}\Z',
                message="Phone number must be 10 digits"
            )
        ]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'customers'
        ordering = ['name']

    def __str__(self):
        return self.name