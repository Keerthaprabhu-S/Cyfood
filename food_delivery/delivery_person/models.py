from django.db import models
from django.conf import settings
from django.core.validators import RegexValidator
from django.core.validators import MinValueValidator, MaxValueValidator
STATE_CHOICES = [
    ("Andhra Pradesh", "Andhra Pradesh"),
    ("Arunachal Pradesh", "Arunachal Pradesh"),
    ("Assam", "Assam"),
    ("Bihar", "Bihar"),
    ("Chhattisgarh", "Chhattisgarh"),
    ("Goa", "Goa"),
    ("Gujarat", "Gujarat"),
    ("Haryana", "Haryana"),
    ("Himachal Pradesh", "Himachal Pradesh"),
    ("Jharkhand", "Jharkhand"),
    ("Karnataka", "Karnataka"),
    ("Kerala", "Kerala"),
    ("Madhya Pradesh", "Madhya Pradesh"),
    ("Maharashtra", "Maharashtra"),
    ("Manipur", "Manipur"),
    ("Meghalaya", "Meghalaya"),
    ("Mizoram", "Mizoram"),
    ("Nagaland", "Nagaland"),
    ("Odisha", "Odisha"),
    ("Punjab", "Punjab"),
    ("Rajasthan", "Rajasthan"),
    ("Sikkim", "Sikkim"),
    ("Tamil Nadu", "Tamil Nadu"),
    ("Telangana", "Telangana"),
    ("Tripura", "Tripura"),
    ("Uttar Pradesh", "Uttar Pradesh"),
    ("Uttarakhand", "Uttarakhand"),
    ("West Bengal", "West Bengal"),
    ("Andaman and Nicobar Islands", "Andaman and Nicobar Islands"),
    ("Chandigarh", "Chandigarh"),
    ("Dadra and Nagar Haveli and Daman and Diu",
     "Dadra and Nagar Haveli and Daman and Diu"),
    ("Delhi", "Delhi"),
    ("Jammu and Kashmir", "Jammu and Kashmir"),
    ("Ladakh", "Ladakh"),
    ("Lakshadweep", "Lakshadweep"),
    ("Puducherry", "Puducherry"),
]
choice_status=[('available','Available'),('not_available','Not_available'),('busy','Busy')]
class delivery_person(models.Model):
    state=models.CharField(max_length=50,choices=STATE_CHOICES)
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
    person_status=models.CharField(max_length=20,choices=choice_status,default='not_available')
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        validators=[
            MinValueValidator(-90),
            MaxValueValidator(90)
        ]
    )
    
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        validators=[
            MinValueValidator(-180),
            MaxValueValidator(180)
        ]
    )
    
    class Meta:
        db_table='delivery_person'
        ordering=['name']
        constraints=[ models.CheckConstraint(
            condition=models.Q(
                latitude__gte=-90,
                latitude__lte=90
            ),
            name="valid_delivery_person_latitude"
        ),
        models.CheckConstraint(
            condition=models.Q(
                longitude__gte=-180,
                longitude__lte=180
            ),
            name="valid_delivery_person_longitude"
        ),models.CheckConstraint(
                            condition=models.Q(
                                state__in=[value for value, label in STATE_CHOICES],
                                  ),
                            violation_error_message="Enter correct state",
                            name="Valid delivery person state"
                        ),models.CheckConstraint(
                        condition=models.Q(
                            person_status__in=[value for value, label in choice_status],
                              ),
                        violation_error_message="Enter correct availability",
                        name="valid_availability"
                    )]
    def __str__(self):
        return self.name