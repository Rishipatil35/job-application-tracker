from django.db.models import Q

from .models import JobApplication


def filter_applications(queryset, *, query='', status=''):
    if query:
        queryset = queryset.filter(Q(company__icontains=query) | Q(role__icontains=query))
    if status in JobApplication.Status.values:
        queryset = queryset.filter(status=status)
    return queryset
