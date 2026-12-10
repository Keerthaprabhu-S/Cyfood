from django.db import models


# Create your models here.
class login(models.Model):
    role_status=[('customer','customer'),
                 ('delivery_person','Delivery_person'),
                 ('restaurant_manager','Restaurant_manager')]
    username=models.CharField(max_length=50)
    password=models.CharField(max_length=128)
    role=models.CharField(max_length=20,choices=role_status,default='customer')
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = "login"
        ordering = ["username"]
        constraints = [
        models.UniqueConstraint(
            fields=['username', 'role'],
            name='unique_username_role'
        )
        ]
    def __str__(self):
        return self.username

