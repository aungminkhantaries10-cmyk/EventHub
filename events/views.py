from django.db.models import Q, F, Count

from rest_framework import generics
from rest_framework.permissions import (
    AllowAny,
    IsAdminUser,
    SAFE_METHODS
)

from .models import Event
from .serializers import EventSerializer


# --------------------------------
# TASK 3: ORM QUERIES
# --------------------------------

def get_optimized_events():
    return Event.objects.filter(
        is_active=True
    ).select_related(
        'category',
        'organizer'
    ).prefetch_related(
        'attendees'
    )


def get_cheap_or_webdev_events():
    return Event.objects.filter(
        Q(price__lt=50) | Q(category__slug='webdev')
    )


def get_overbooked_events():
    return Event.objects.annotate(
        attendee_count=Count('attendees')
    ).filter(
        attendee_count__gt=F('max_capacity')
    )


# --------------------------------
# API PERMISSIONS
# --------------------------------

class EventPermissionsMixin:

    def get_permissions(self):
        if self.request.method in SAFE_METHODS:
            return [AllowAny()]

        return [IsAdminUser()]


# --------------------------------
# TASK 4: REST API VIEWS
# --------------------------------

class EventListCreateView(
    EventPermissionsMixin,
    generics.ListCreateAPIView
):

    serializer_class = EventSerializer

    def get_queryset(self):

        # Management requests can access all records.
        if self.request.method == 'POST':
            queryset = Event.objects.all()

        else:
            # Public listing returns active events.
            queryset = get_optimized_events()

        # Filter by category slug
        category = self.request.query_params.get(
            'category'
        )

        if category:
            queryset = queryset.filter(
                category__slug=category
            )

        # Filter by maximum price
        max_price = self.request.query_params.get(
            'max_price'
        )

        if max_price:
            queryset = queryset.filter(
                price__lt=max_price
            )

        # Special Task 3 filters
        special_filter = self.request.query_params.get(
            'filter'
        )

        if special_filter == 'cheap_or_webdev':
            queryset = queryset.filter(
                Q(price__lt=50) |
                Q(category__slug='webdev')
            )

        elif special_filter == 'overbooked':

            queryset = queryset.annotate(
                attendee_count=Count('attendees')
            ).filter(
                attendee_count__gt=F('max_capacity')
            )

        return queryset


class EventDetailView(
    EventPermissionsMixin,
    generics.RetrieveUpdateDestroyAPIView
):

    serializer_class = EventSerializer

    queryset = Event.objects.select_related(
        'category',
        'organizer'
    ).prefetch_related(
        'attendees'
    )