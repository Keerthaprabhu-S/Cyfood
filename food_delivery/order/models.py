from django.db import models
from customers.models import customers
from restaurant.models import restaurant,food
from delivery_person.models import delivery_person

from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import timedelta

def get_expire_time():
    return timezone.now() + timedelta(minutes=10)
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
order_status = [
    ('pending', 'Pending'),
    ('delivered', 'Delivered'),
    ('cancelled', 'Cancelled'),
     ('accepted', 'Accepted'),
     ('confirmed','Confirmed'),
     ('picked_up', 'Picked Up'),
     ('expired', 'Expired'),
    ('rejected', 'Rejected')
]
class order(models.Model):
    customer=models.ForeignKey(customers,on_delete=models.PROTECT,related_name='cus_orders')
    restaurant=models.ForeignKey(restaurant,on_delete=models.PROTECT,related_name='res_orders')
    address=models.TextField(max_length=1000)
    state=models.CharField(max_length=50,choices=STATE_CHOICES)
    delivery_person=models.ForeignKey(delivery_person,on_delete=models.PROTECT,related_name='del_orders',null=True,blank=True)
    status = models.CharField(
    max_length=20,
    choices=order_status,
    default='pending'
)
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
    created_at = models.DateTimeField(auto_now_add=True)
    expire_time = models.DateTimeField(default=get_expire_time)
    food_charge=models.IntegerField()
    delivery_charge=models.IntegerField()
    total_amount=models.IntegerField()
    cancellation_reason = models.CharField(
    max_length=255,
    null=True,
    blank=True
)
    def save(self, *args, **kwargs):
        self.total_amount = self.food_charge + self.delivery_charge
        super().save(*args, **kwargs)
    def __str__(self):
        return f"{self.customer.name} - {self.id}"
    class Meta:
        db_table='orders'
        ordering=['-id']
        constraints=[ models.CheckConstraint(
                            condition=models.Q(
                                state__in=[value for value, label in STATE_CHOICES],
                                  ),
                            violation_error_message="Enter correct state",
                            name="Valid order state location"
                        ),models.CheckConstraint(
            condition=models.Q(
                latitude__gte=-90,
                latitude__lte=90
            ),
            name="valid_order_latitude"
        ),
        models.CheckConstraint(
            condition=models.Q(
                longitude__gte=-180,
                longitude__lte=180
            ),
            name="valid_order_longitude"
        ),models.CheckConstraint(
                                condition=models.Q(
                                    status__in=[value for value,label in order_status]
                                      ),
                                violation_error_message="Enter correct status",
                                name="valid_order_status"
                            )

        ]
class order_items(models.Model):
    order_id=models.ForeignKey(order,on_delete=models.PROTECT)
    food_name=models.ForeignKey(food,on_delete=models.PROTECT)
    price=models.IntegerField()
    quantity=models.IntegerField(validators=[MinValueValidator(1)])
    def __str__(self):
        return f"{self.food_name.name} - {self.order_id}"
    class Meta:
        db_table='order_items'
        ordering=['order_id']
        constraints=[
            models.CheckConstraint( condition=models.Q(quantity__gte=1),
    name="valid_quantity")
        ]


