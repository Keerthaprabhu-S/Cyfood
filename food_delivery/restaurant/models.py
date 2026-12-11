from django.db import models
from django.core.validators import RegexValidator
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
class restaurant(models.Model):
    
    state=models.CharField(max_length=50,choices=STATE_CHOICES)
    district=models.CharField(max_length=50)
    address=models.TextField(
    max_length=1000,    
    blank=True, default=""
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
    def save(self, *args, **kwargs):
        if not self.address:
            self.address = self.district

        super().save(*args, **kwargs)

    

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    state__in=[value for value, label in STATE_CHOICES],
                      ),
                violation_error_message="Enter correct state",
                name="valid_state"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    food_type__in=[value for value,label in food_choice]
                      ),
                violation_error_message="Enter correct food_type",
                name="valid_food_type"
            ),

    ]