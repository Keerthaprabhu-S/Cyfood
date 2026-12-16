from django.db import models
from django.core.validators import RegexValidator
from location.models import location
from django.conf import settings

food_choice=[('veg','Veg'),('non_veg','Non_veg'),('both','Both')]
class restaurant(models.Model): 
    location=models.ForeignKey(location,on_delete=models.PROTECT,related_name='restaurent_location')
    res_login=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='restaurant_login')   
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
            self.address = self.location.district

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
type_choice=[('veg','Veg'),('non_veg','Non_veg')]
avai_choice=[('available','Available'),('not_available','Not_available')]
class food(models.Model):
    name=models.CharField(max_length=100)
    price=models.IntegerField()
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
                                               )
        
            ]
    def __str__(self):
        return f"{self.name} - {self.restaurant.name}"
