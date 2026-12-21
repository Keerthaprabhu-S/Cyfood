from rest_framework import viewsets, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from login.permissions import Iscustomer
from .serializer import LocationSerializer
from restaurant.models import restaurant
from delivery_person.models import delivery_person
from restaurant.models import food, restaurant
from .distance import calculate_distance
from math import cos, radians


class res_avai_viewset(viewsets.ViewSet):
    permission_classes = [Iscustomer]

    def create(self, request):
        serializer = LocationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        state = data['state']
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])

        radius = 10

        # Bounding box calculation
        lat_diff = radius / 111
        lon_diff = radius / (111 * cos(radians(latitude)))

        restaurant_objs = restaurant.objects.filter(
            location__state=state,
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
                {'message': 'No nearby restaurants available in your state '},
                status=status.HTTP_404_NOT_FOUND
            )

        del_objs = delivery_person.objects.filter(
            location__state=state
        )

        if not del_objs.exists():
            return Response(
                {'message': 'No delivery persons in your state'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        nearby_restaurants = []

        # Haversine distance calculation
        for res in restaurant_objs:
            distance = calculate_distance(
                latitude,
                longitude,
                res.latitude,
                res.longitude
            )

            if distance <= radius:
                nearby_restaurants.append({
                    'restaurant_id': res.id,
                    'name': res.name,
                    'distance': round(distance, 2)
                })

        nearby_restaurants.sort(key=lambda x: x['distance'])

        return Response(
            nearby_restaurants,
            status=status.HTTP_200_OK
        )


class del_avai_viewset(viewsets.ViewSet):
    permission_classes = [Iscustomer]

    def create(self, request):

        res_obj = get_object_or_404(
            restaurant,
            id=request.data.get('restaurant_id')
        )

        food_list = request.data.get('food_list')

        if not food_list:
            return Response(
                {'message': 'Please select food items'},
                status=status.HTTP_400_BAD_REQUEST
            )

        latitude = float(res_obj.latitude)
        longitude = float(res_obj.longitude)

        radius = 5

        # Bounding box calculation
        lat_diff = radius / 111
        lon_diff = radius / (111 * cos(radians(latitude)))

        del_objs = delivery_person.objects.filter(
            location__state=res_obj.location.state,
            status__in=['available', 'busy'],
            latitude__range=(
                latitude - lat_diff,
                latitude + lat_diff
            ),
            longitude__range=(
                longitude - lon_diff,
                longitude + lon_diff
            )
        )

        available_persons = []
        busy_persons = []

        for person in del_objs:
            distance = calculate_distance(
                latitude,
                longitude,
                person.latitude,
                person.longitude
            )

            if distance <= radius:

                if person.status == 'available':
                    available_persons.append(person)

                elif person.status == 'busy':
                    busy_persons.append(person)

        if available_persons or busy_persons:

            food_charge = 0
            order_food_list = []

            # Validate food items and calculate food charge
            for item in food_list:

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
                    restaurant=res_obj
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
            customer_latitude = float(request.data['latitude'])
            customer_longitude = float(request.data['longitude'])

            # Calculate restaurant-to-customer distance
            distance = calculate_distance(
                res_obj.latitude,
                res_obj.longitude,
                customer_latitude,
                customer_longitude
            )

            if distance > 10:
                return Response(
                    {'message': 'Delivery location is outside the range'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Calculate delivery charge
            delivery_charge = 20 + round(distance * 5)

            # Calculate total amount
            total_amount = food_charge + delivery_charge

            # Calculate settlement amounts
            restaurant_amount = round(food_charge * 0.90)

            delivery_person_amount = round(delivery_charge * 0.80)

            platform_amount = (
                total_amount
                - restaurant_amount
                - delivery_person_amount
            )

            # Return order summary
            return Response({
                'restaurant_id': res_obj.id,
                'restaurant_name': res_obj.name,
                'food_list': order_food_list,
                'distance': round(distance, 2),
                'food_charge': food_charge,
                'delivery_charge': delivery_charge,
                'total_amount': total_amount,
                'delivery_available': bool(available_persons),
                'can_wait': not available_persons and bool(busy_persons),
                'next':'proceed/halt'
            }, status=status.HTTP_200_OK)
        return Response({
            'delivery_available': False,
            'can_wait': False,
            'message': 'No nearby delivery persons available. '
                       'Please select another restaurant.'
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)