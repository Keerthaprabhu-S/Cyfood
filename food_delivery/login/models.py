from django.db import models

role_status=[('customer','customer'),
                 ('delivery_person','Delivery_person'),
                 ('restaurant','Restaurant')]
class login(models.Model):
    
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
        ),
        models.CheckConstraint(
            condition=models.Q(role__in=[value for value,label in role_status ]),
            violation_error_message="Enter the correct role",
            name="valid_login_role"
        )
        ]
    def __str__(self):
        return f"{self.username}-{self.role}"

