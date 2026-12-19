from celery import shared_task

from apps.directories.models import Directory

from .services import find_duplicates, run_validation


@shared_task(name="quality.validate_directory")
def validate_directory_task(directory_id: int) -> int:
    directory = Directory.objects.alive().filter(pk=directory_id).first()
    if directory is None:
        return 0
    run = run_validation(directory, trigger="schedule")
    return run.issues_count


@shared_task(name="quality.find_duplicates")
def find_duplicates_task(directory_id: int) -> int:
    directory = Directory.objects.alive().filter(pk=directory_id).first()
    if directory is None:
        return 0
    return find_duplicates(directory)
