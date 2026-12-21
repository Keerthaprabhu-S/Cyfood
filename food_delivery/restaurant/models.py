from django.db import models
from django.core.validators import RegexValidator

from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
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

food_choice=[('veg','Veg'),('non_veg','Non_veg'),('both','Both')]
ava_choice=[('opened','Opened'),('closed','closed')]
class restaurant(models.Model): 
    state=models.CharField(max_length=50,choices=STATE_CHOICES)
    res_login=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='restaurant_login')   
    address=models.TextField(
    max_length=1000
    )
    phone = models.CharField(
        max_length=10,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^[0-9]{10}\Z',
                message="Phone number must be 10 digits"
            )
        ])
    name = models.CharField(max_length=50)
    food_type=models.CharField(max_length=10,choices=food_choice)
    available=models.CharField(max_length=10,choices=ava_choice,default='closed')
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
        db_table = 'restaurant'
        ordering = ['name']

        constraints = [models.CheckConstraint(
                            condition=models.Q(
                                state__in=[value for value, label in STATE_CHOICES],
                                  ),
                            violation_error_message="Enter correct state",
                            name="Valid restaurant state location"
                        ),
            models.CheckConstraint(
                condition=models.Q(
                    food_type__in=[value for value, label in food_choice]
                ),
                violation_error_message="Enter correct food type",
                name="valid_food_type"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    available__in=[value for value, label in ava_choice]
                ),
                violation_error_message="Enter correct opened/closed status",
                name="valid_open_close_type"
            ),
            models.CheckConstraint(
    condition=models.Q(
        latitude__gte=-90,
        latitude__lte=90
    ),
    name="valid_restaurant_latitude"
),
models.CheckConstraint(
    condition=models.Q(
        longitude__gte=-180,
        longitude__lte=180
    ),
    name="valid_restaurant_longitude"
),

        ]
    def __str__(self):
        return self.name
type_choice=[('veg','Veg'),('non_veg','Non_veg')]
avai_choice=[('available','Available'),('not_available','Not_available')]

class food(models.Model):
    name=models.CharField(max_length=100)
    price=models.IntegerField(validators=[MinValueValidator(1)])
    type=models.CharField(max_length=10,choices=type_choice)
    food_status=models.CharField(max_length=20,choices=avai_choice,default='available')
    restaurant=models.ForeignKey(restaurant,on_delete=models.CASCADE,related_name='foods')
    class Meta:
        db_table='food'
        ordering=['name']
        constraints = [
                    
                    models.CheckConstraint(
                        condition=models.Q(
                            food_status__in=[value for value,label in avai_choice]
                              ),
                        violation_error_message="Enter correct availability",
                        name="valid_food_availability"
                    ),
                    models.CheckConstraint(
                                            condition=models.Q(
                                                type__in=[value for value,label in type_choice]
                                                  ),
                                            violation_error_message="Enter correct food type",
                                            name="valid_restaurant_food_type"
                                        ),
                       models.UniqueConstraint(
                                                   fields=['name', 'restaurant'],
                                                   name='unique_restaurant_food'
                                               ),
                                               models.CheckConstraint(
    condition=models.Q(price__gt=0),
    name="valid_food_price"
)
        
            ]
    def __str__(self):
        return f"{self.name} - {self.restaurant.name}"
