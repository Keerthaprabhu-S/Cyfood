from django.db import models
from django.core.validators import RegexValidator
from location.models import location
from login.models import login
food_choice=[('veg','Veg'),('non_veg','Non_veg'),('both','Both')]
class restaurant(models.Model): 
    location=models.ForeignKey(location,on_delete=models.PROTECT,related_name='restaurent_location')
    res_login=models.OneToOneField(login,on_delete=models.CASCADE,related_name='restaurant_login')   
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
        db_table='restaurant'
        ordering=['name']
        constraints = [
            
            models.CheckConstraint(
                condition=models.Q(
                    food_type__in=[value for value,label in food_choice]
                      ),
                violation_error_message="Enter correct food_type",
                name="valid_food_type"
            ),

    ]
    def __str__(self):
        return self.name