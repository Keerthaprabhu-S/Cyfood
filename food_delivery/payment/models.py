from django.db import models
from customers.models import customers
from order.models import order
from django.core.validators import MinValueValidator
class wallet(models.Model):
    customer=models.OneToOneField(customers,on_delete=models.CASCADE)
    balance_amount=models.IntegerField(validators=[MinValueValidator(0)], default=0)
    def __str__(self):
        return self.customer.name
    class Meta:
        db_table='wallet'
        ordering=['customer']
        constraints=[models.CheckConstraint(condition=models.Q(balance_amount__gte=0),
                                                    name='valid_wallet_balance',
                                                    violation_error_message='Enter correct amount'
                                            )]
type_choice=[('add_amount','Add_amount'),('delivery','Delivery'),('refund','refund')]
class transaction(models.Model):
    wallet_id=models.ForeignKey(wallet,on_delete=models.PROTECT)
    amount=models.IntegerField(validators=[MinValueValidator(1)])
    type=models.CharField(max_length=20,choices=type_choice)
    order_id=models.ForeignKey(order,on_delete=models.PROTECT,null=True,
    blank=True)
    def __str__(self):
        return str(self.id)
    class Meta:
        db_table='transactions'
        ordering=['-id']
        constraints=[models.CheckConstraint( condition=models.Q(
                                            type__in=[value for value,label in type_choice]
                                              ),
                                        violation_error_message="Enter correct status",
                                        name="valid_type_status"),
                                        models.CheckConstraint( condition=models.Q(
                                            amount__gte=1
                                              ),
                                        violation_error_message="Enter correct amount",
                                        name="valid_amount")]
settlement_choices = [
    ('pending', 'Pending'),
    ('completed', 'Completed'),
    ('cancelled', 'Cancelled'),
    
]
class settlement(models.Model):
    status = models.CharField(
    max_length=20,
    choices=settlement_choices,
    default='pending'
)
    order = models.OneToOneField(
            order,
            on_delete=models.PROTECT
        )

    restaurant_amount = models.DecimalField(
            max_digits=10,
            decimal_places=2
        )

    delivery_person_amount = models.DecimalField(
            max_digits=10,
            decimal_places=2
        )

    platform_amount = models.DecimalField(
            max_digits=10,
            decimal_places=2
        )     

        

    class Meta:
            db_table = 'settlement'
            constraints=[models.CheckConstraint(
    condition=models.Q(
        status__in=[value for value, label in settlement_choices]
    ),
    name="valid_settlement_status",
    violation_error_message="Enter correct settlement status"
)]
    def __str__(self):
            return str(self.order.id)