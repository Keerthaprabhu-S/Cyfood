from rest_framework import viewsets, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from login.permissions import Iscustomer
from .serializer import LocationSerializer
from restaurant.models import food, restaurant
from delivery_person.models import delivery_person
from .distance import calculate_distance
from math import cos, radians
from django.core.cache import cache
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers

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