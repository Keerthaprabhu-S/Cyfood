from rest_framework import viewsets, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from login.permissions import Iscustomer,Isdelivery_person,Isrestaurant
from .serializer import LocationSerializer
from restaurant.models import food, restaurant
from restaurant.permissions import IsrestaurantOwner
from delivery_person.models import delivery_person
from .distance import calculate_distance
from math import cos, radians
from django.core.cache import cache
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from django.utils import timezone
from django.db import transaction as db_transaction
from .models import order

@extend_schema(tags=["Order"])
class res_avai_viewset(viewsets.ViewSet):
    permission_classes = [Iscustomer]

    @extend_schema(
        request=LocationSerializer,
        summary="Find nearby restaurants",
       
    )

    def create(self, request):

        serializer = LocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        key = f"profile_{request.user.id}"

        cache.set(key, {
            'stage': 'location',
            **data
        }, timeout=6000)

        state = data['state']
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])

        radius = 10

        lat_diff = radius / 111
        lon_diff = radius / (111 * cos(radians(latitude)))

        restaurant_objs = restaurant.objects.filter(
            state=state,
            latitude__range=(
                latitude - lat_diff,
                latitude + lat_diff
            ),
            longitude__range=(
                longitude - lon_diff,
                longitude + lon_diff
            )
        )

        if not restaurant_objs.exists():
            return Response(
                {'message': 'No nearby restaurants available in your state'},
                status=status.HTTP_404_NOT_FOUND
            )

        restaurant_objs = restaurant_objs.filter(
            available='opened'
        )

        if not restaurant_objs.exists():
            return Response(
                {'message': 'No nearby restaurants are opened'},
                status=status.HTTP_404_NOT_FOUND
            )

        del_objs = delivery_person.objects.filter(
            state=state
        )

        if not del_objs.exists():
            return Response(
                {'message': 'No delivery persons in your state'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        nearby_restaurants = []

        for res in restaurant_objs:

            distance = calculate_distance(
                latitude,
                longitude,
                float(res.latitude),
                float(res.longitude)
            )

            if distance <= radius:
                nearby_restaurants.append({
                    'restaurant_id': res.id,
                    'name': res.name,
                    'distance': round(distance, 2)
                })

        if not nearby_restaurants:
            return Response(
                {'message': 'No restaurants within 10 km'},
                status=status.HTTP_404_NOT_FOUND
            )

        nearby_restaurants.sort(
            key=lambda x: x['distance']
        )

        return Response(
            nearby_restaurants,
            status=status.HTTP_200_OK
        )


@extend_schema(tags=["Order"])
class foodsViewset(viewsets.ViewSet):
    permission_classes = [Iscustomer]

    @extend_schema(
        request=inline_serializer(
            name="FoodAvailabilityRequest",
            fields={
                "restaurant": serializers.IntegerField()
            }
        ),
        summary="Get available food items",
       
    )

    def create(self, request):

        res_id = request.data.get('restaurant')

        if not restaurant.objects.filter(
            id=res_id,
            available='opened'
        ).exists():
            return Response(
                {'message': 'Select a valid opened restaurant'},
                status=status.HTTP_404_NOT_FOUND
            )

        food_obj = food.objects.filter(
            restaurant=res_id,
            food_status='available'
        )

        if not food_obj.exists():
            return Response(
                {
                    'message': 'No food items available. '
                               'Please select another restaurant'
                },
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(
            list(food_obj.values(
                'id', 'name', 'price', 'type'
            )),
            status=status.HTTP_200_OK
        )


@extend_schema(tags=["Order"])
class del_avai_viewset(viewsets.ViewSet):
    permission_classes = [Iscustomer]

    @extend_schema(
        request=inline_serializer(
            name="DeliveryAvailabilityRequest",
            fields={
                "restaurant_id": serializers.IntegerField(),
                "food_list": inline_serializer(
                    name="OrderFoodItem",
                    fields={
                        "food_id": serializers.IntegerField(),
                        "quantity": serializers.IntegerField(min_value=1)
                    },
                    many=True
                )
            }
        ),
        summary="Check delivery availability and generate order summary",
       
    )

    def create(self, request):

        key = f"profile_{request.user.id}"

        location_data = cache.get(key)

        if location_data is None:
            return Response(
                {
                    'message': 'Location expired. '
                               'Please select your location again'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        res_obj = get_object_or_404(
            restaurant,
            id=request.data.get('restaurant_id'),
            state=location_data['state'],
            available='opened'
        )

        food_list = request.data.get('food_list')

        if not isinstance(food_list, list) or not food_list:
            return Response(
                {'message': 'Please select valid food items'},
                status=status.HTTP_400_BAD_REQUEST
            )

        latitude = float(res_obj.latitude)
        longitude = float(res_obj.longitude)

        customer_latitude = float(location_data['latitude'])
        customer_longitude = float(location_data['longitude'])

        customer_distance = calculate_distance(
            latitude,
            longitude,
            customer_latitude,
            customer_longitude
        )

        if customer_distance > 10:
            return Response(
                {'message': 'Delivery location is outside the range'},
                status=status.HTTP_400_BAD_REQUEST
            )

        radius = 5

        lat_diff = radius / 111
        lon_diff = radius / (111 * cos(radians(latitude)))

        del_objs = delivery_person.objects.filter(
            state=res_obj.state,
            person_status__in=['available', 'busy'],
            latitude__range=(
                latitude - lat_diff,
                latitude + lat_diff
            ),
            longitude__range=(
                longitude - lon_diff,
                longitude + lon_diff
            )
        )

        if not del_objs.exists():
            return Response(
                {'message': 'No nearby delivery persons'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        del_avai = del_objs.filter(
            person_status='available'
        )

        if not del_avai.exists():
            return Response(
                {
                    'message': 'All nearby delivery persons are busy. '
                               'Please try again later or select another restaurant.'
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        available_persons = []

        for person in del_avai:

            distance = calculate_distance(
                latitude,
                longitude,
                float(person.latitude),
                float(person.longitude)
            )

            if distance <= radius:
                available_persons.append(person)

        if not available_persons:
            return Response(
                {'message': 'No available delivery person within 5 km'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        food_charge = 0
        order_food_list = []

        for item in food_list:

            if not isinstance(item, dict):
                return Response(
                    {'message': 'Invalid food item'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            food_id = item.get('food_id')
            quantity = item.get('quantity')

            if type(quantity) is not int or quantity <= 0:
                return Response(
                    {'message': 'Invalid quantity'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            food_obj = get_object_or_404(
                food,
                id=food_id,
                restaurant=res_obj,
                food_status='available'
            )

            amount = food_obj.price * quantity
            food_charge += amount

            order_food_list.append({
                'food_id': food_obj.id,
                'food_name': food_obj.name,
                'price': food_obj.price,
                'quantity': quantity,
                'amount': amount
            })

        delivery_charge = 20 + round(customer_distance * 5)

        total_amount = food_charge + delivery_charge

        order_summary = {
            
            'restaurant_id': res_obj.id,
            'restaurant_name': res_obj.name,
            'state': location_data['state'],
            'address': location_data['address'],
            'latitude': customer_latitude,
            'longitude': customer_longitude,
            'food_list': order_food_list,
            'distance': round(customer_distance, 2),
            'food_charge': food_charge,
            'delivery_charge': delivery_charge,
            'total_amount': total_amount
        }

        cache.set(
            key,
            order_summary,
            timeout=9000
        )

        return Response(
            order_summary,
            status=status.HTTP_200_OK
        )
@extend_schema(tags=["Delivery Person"])
class delivery_orders(viewsets.ViewSet):
    permission_classes=[Isdelivery_person]
    @extend_schema(
    
    summary="View nearby available orders",
    request=None,
    responses=None
   
)
    def list(self,request):
        del_obj=delivery_person.objects.get(delivery_login=request.user)
        if del_obj.person_status!='available':
            return Response({"message":"you are currently busy or not available"},status=status.HTTP_400_BAD_REQUEST)
        del_latitude=float(del_obj.latitude)
        del_longitude=float(del_obj.longitude)
        radius=8
        lat_diff=radius/111
        lon_diff=radius/(111*cos(radians(del_latitude)))
        order_list=order.objects.filter(status='pending', restaurant__latitude__range=(
                del_latitude - lat_diff,
                del_latitude + lat_diff
            ),
            restaurant__longitude__range=(
                del_longitude - lon_diff,
                del_longitude + lon_diff
            ),restaurant__state=del_obj.state,expire_time__gt=timezone.now())
        
        orders = []

        for items in order_list:
            restaurant_distance = calculate_distance(
                del_latitude,
                del_longitude,
                float(items.restaurant.latitude),
                float(items.restaurant.longitude)
            )

            if restaurant_distance <= radius:
                orders.append({
                    "order_id": items.pk,
                    "expire_time": items.expire_time,
                    "restaurant_distance": round(restaurant_distance, 2),
                    "delivery_distance": round(calculate_distance(
                        float(items.restaurant.latitude),
                        float(items.restaurant.longitude),
                        float(items.latitude),
                        float(items.longitude)
                    ), 2),
                    "delivery_charge": items.delivery_charge
                })

        if not orders:
            return Response(
                {"message": "No orders available now. Come back later"},
                status=status.HTTP_200_OK
            )

        return Response(
            {"available_orders": orders},
            status=status.HTTP_200_OK
        )
@extend_schema(tags=["Delivery Person"])
class order_acceptance(viewsets.ViewSet):
    permission_classes = [Isdelivery_person]

    @extend_schema(
        summary="Accept an available order",
      
        request=inline_serializer(
            name="OrderAcceptanceRequest",
            fields={
                "order_id": serializers.IntegerField(min_value=1)
            }
        ),
        responses=None
    )
    def create(self, request):
        order_id = request.data.get('order_id')

        if not order_id:
            return Response(
                {"message": "Order ID is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        if type(order_id) is not int or order_id <= 0:
            return Response(
                {"message": "Order ID must be a positive integer"},
                status=status.HTTP_400_BAD_REQUEST
            )

        with db_transaction.atomic():

            del_obj = get_object_or_404(
                delivery_person.objects.select_for_update(),
                delivery_login=request.user
            )

            if del_obj.person_status != 'available':
                return Response(
                    {"message": "You are currently busy or not available"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            order_obj = get_object_or_404(
                order.objects.select_for_update(),
                pk=order_id
            )

            if order_obj.status != 'pending':
                return Response(
                    {"message": "Order is not available. Select another order"},
                    status=status.HTTP_409_CONFLICT
                )

            if order_obj.expire_time <= timezone.now():
                return Response(
                    {"message": "Order has expired"},
                    status=status.HTTP_409_CONFLICT
                )

            if order_obj.restaurant.state != del_obj.state:
                return Response(
                    {"message": "Order is outside your state"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            distance = calculate_distance(
                float(del_obj.latitude),
                float(del_obj.longitude),
                float(order_obj.restaurant.latitude),
                float(order_obj.restaurant.longitude)
            )

            if distance > 8:
                return Response(
                    {"message": "Order is outside your delivery radius"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            

            del_obj.person_status = 'busy'
            del_obj.save(update_fields=['person_status'])
            order_obj.status = 'accepted'
            order_obj.delivery_person = del_obj
            order_obj.save(update_fields=['status', 'delivery_person'])
            

        return Response(
            {
                "message": "Order accepted successfully",
                "order_id": order_obj.pk
            },
            status=status.HTTP_200_OK
        )
@extend_schema(tags=["restaurant"])
class restaurant_acceptance(viewsets.ViewSet):
    permission_classes = [Isrestaurant]
    @extend_schema(
           summary="Accept an available order",
                 
                   request=inline_serializer(
                       name="OrderAcceptanceRequest",
                       fields={
                           "order_id": serializers.IntegerField(min_value=1)
                       }
                   ),
                   responses=None
    )

    def create(self, request):
        order_id = request.data.get('order_id')

        if order_id is None:
            return Response(
                {"message": "Order ID is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if type(order_id) is not int or order_id <= 0:
            return Response(
                {"message": "Order ID must be a positive integer"},
                status=status.HTTP_400_BAD_REQUEST
            )

        restaurant_obj = get_object_or_404(
            restaurant,
            res_login=request.user
        )

        order_obj = get_object_or_404(
            order,
            pk=order_id,
            restaurant_id=restaurant_obj.pk
        )

        updated = order.objects.filter(
            pk=order_obj.pk,
            restaurant_id=restaurant_obj.pk,
            status='accepted'
        ).update(status='confirmed')

        if not updated:
            return Response(
                {"message": "Order is not available for confirmation"},
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            {"message": "Order confirmed"},
            status=status.HTTP_200_OK
        )