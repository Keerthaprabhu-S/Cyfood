from django.db import models

# Create your models here.
class login(models.Model):
    username=models.CharField(max_length=100)
    password=models.CharField(max_length=10)
    role=models.CharField(max_length=100)
    class Meta:
        db_table = "login"
        ordering = ["username"]
    def __str__(self):
        return self.username

