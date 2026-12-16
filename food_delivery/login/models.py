from django.db import models
from django.contrib.auth.models import AbstractUser

role_status=[('customer','customer'),
                 ('delivery_person','Delivery_person'),
                 ('restaurant','Restaurant')]
class login(AbstractUser):  
    role=models.CharField(max_length=20,choices=role_status,default='customer')
    class Meta:
        db_table = "login"
        ordering = ["username"]
        constraints = [        
        models.CheckConstraint(
            condition=models.Q(role__in=[value for value,label in role_status ]),
            violation_error_message="Enter the correct role",
            name="valid_login_role"
        )
        ]
    def __str__(self):
        return f"{self.username}-{self.role}"

