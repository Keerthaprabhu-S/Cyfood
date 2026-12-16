from django.db import models
from django.conf import settings

from location.models import location
from django.core.validators import RegexValidator
choice_status=[('available','Available'),('not_available','Not_available')]
class delivery_person(models.Model):
    location=models.ForeignKey(location,on_delete=models.PROTECT,related_name='delivery_person_location')
    delivery_login=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='delivery')  
    name=models.CharField(max_length=100)
    phone=models.CharField(max_length=10,
            unique=True,
        validators=[RegexValidator(
                        regex=r'^[0-9]{10}\Z',
                        message="Phone number must be 10 digits"
                    )]
    )
    email=models.EmailField(unique=True)
    person_status=models.CharField(max_length=20,choices=choice_status)
    
    class Meta:
        db_table='delivery_person'
        ordering=['name']
        constraints=[models.CheckConstraint(
                        condition=models.Q(
                            person_status__in=[value for value, label in choice_status],
                              ),
                        violation_error_message="Enter correct availability",
                        name="valid_availability"
                    )]
    def __str__(self):
        return self.name