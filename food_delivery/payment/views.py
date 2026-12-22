from rest_framework.response import Response
from rest_framework import viewsets, status
from login.permissions import Iscustomer
from .models import wallet, transaction, settlement
from django.db import transaction as db_transaction
from django.core.cache import cache
from django.shortcuts import get_object_or_404
from order.models import order, order_items
from django.urls import reverse
from decimal import Decimal
from customers.models import customers
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers

@extend_schema(tags=["Payment"])
class paymentViewset(viewsets.ViewSet):
    permission_classes = [Iscustomer]

    @extend_schema(
        request=inline_serializer(
            name="PaymentRequest",
            fields={
                "password": serializers.CharField(write_only=True)
            }
        ),
        summary="Make payment using wallet"
    )

    def create(self, request):

        password = request.data.get('password')

        if not password or not request.user.check_password(password):
            return Response(
                {'message': 'Incorrect password'},
                status=status.HTTP_400_BAD_REQUEST
            )

        key = f"profile_{request.user.id}"

        order_summary = cache.get(key)

        if not order_summary or 'total_amount' not in order_summary:
            return Response(
                {'message': 'Order summary expired or unavailable'},
                status=status.HTTP_400_BAD_REQUEST
            )

        total = order_summary['total_amount']

        with db_transaction.atomic():

            user_obj = get_object_or_404(
                wallet.objects.select_for_update(),
                customer__cus_login=request.user
            )

            if user_obj.balance_amount < total:
                return Response({
                    'message': 'Insufficient wallet balance',
                    'wallet_balance': user_obj.balance_amount,
                    'total_amount': total,
                    'required_amount': total - user_obj.balance_amount,
                    'next_step': {
                        'method': 'POST',
                        'url': reverse('payment:add_amount')
                    }
                }, status=status.HTTP_400_BAD_REQUEST)

            user_obj.balance_amount -= total

            user_obj.save(update_fields=['balance_amount'])

            order_obj = order.objects.create(
                customer=user_obj.customer,
                restaurant_id=order_summary['restaurant_id'],
                address=order_summary['address'],
                state=order_summary['state'],
                latitude=order_summary['latitude'],
                longitude=order_summary['longitude'],
                food_charge=order_summary['food_charge'],
                delivery_charge=order_summary['delivery_charge']
            )

            for item in order_summary['food_list']:

                order_items.objects.create(
                    order_id=order_obj,
                    food_name_id=item['food_id'],
                    price=item['price'],
                    quantity=item['quantity']
                )

            transaction_obj = transaction.objects.create(
                wallet_id=user_obj,
                amount=order_obj.total_amount,
                type='delivery',
                order_id=order_obj
            )

            restaurant_amount = (
                Decimal(order_obj.food_charge) * Decimal('0.90')
            )

            delivery_person_amount = (
                Decimal(order_obj.delivery_charge) * Decimal('0.80')
            )

            platform_amount = (
                Decimal(order_obj.total_amount)
                - restaurant_amount
                - delivery_person_amount
            )

            settlement_obj = settlement.objects.create(
                order=order_obj,
                restaurant_amount=restaurant_amount,
                delivery_person_amount=delivery_person_amount,
                platform_amount=platform_amount
            )

            db_transaction.on_commit(
                lambda: cache.delete(key)
            )

        return Response({
            'message': 'Payment successful',
            'order_id': order_obj.id,
            'transaction_id': transaction_obj.id,
            'paid_amount': order_obj.total_amount,
            'wallet_balance': user_obj.balance_amount,
            'order_status': order_obj.status
        }, status=status.HTTP_201_CREATED)
@extend_schema(tags=["Payment"])
class addAmountViewset(viewsets.ViewSet):
    permission_classes = [Iscustomer]

    @extend_schema(
        request=inline_serializer(
            name="AddAmountRequest",
            fields={
                "amount": serializers.IntegerField(min_value=1)
            }
        ),
        summary="Add amount to customer wallet"
    )

    def create(self, request):

        amount = request.data.get('amount')

        if type(amount) is not int or amount <= 0:
            return Response(
                {'message': 'Enter a valid amount'},
                status=status.HTTP_400_BAD_REQUEST
            )
        customer_obj = get_object_or_404(
                customers,
                cus_login=request.user
            )

        with db_transaction.atomic():

            user_obj, created = wallet.objects.select_for_update().get_or_create(
                customer=customer_obj,
                defaults={"balance_amount": 0}
        )

            user_obj.balance_amount += amount

            user_obj.save(update_fields=['balance_amount'])

            transaction_obj = transaction.objects.create(
                wallet_id=user_obj,
                amount=amount,
                type='add_amount'
            )

        return Response({
            'message': 'Amount added successfully',
            'added_amount': amount,
            'wallet_balance': user_obj.balance_amount,
            'transaction_id': transaction_obj.id
        }, status=status.HTTP_200_OK)