from django.db import models
from django.core.validators import RegexValidator

from django.conf import settings


class customers(models.Model):
    cus_login=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='customer')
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

    

    class Meta:
        db_table = 'customer'
        ordering = ['name']

    def __str__(self):
        return self.name