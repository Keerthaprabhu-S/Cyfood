from django.contrib import admin
from .models import wallet,transaction,settlement
admin.site.register(wallet)
admin.site.register(transaction)
admin.site.register(settlement)


# Register your models here.
