from celery import shared_task

from .models import Directory
from .services import recalculate_criticality


@shared_task(name="directories.recalculate_criticality")
def recalculate_criticality_task(directory_id: int | None = None) -> int:
    directories = Directory.objects.alive()
    if directory_id:
        directories = directories.filter(pk=directory_id)
    updated = 0
    for directory in directories:
        recalculate_criticality(directory)
        updated += 1
    return updated
