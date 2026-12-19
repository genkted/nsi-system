from celery import shared_task

from .services import process_export_job, process_import_job


@shared_task(name="imports.process_import_job")
def run_import_job(job_id: int) -> None:
    process_import_job(job_id)


@shared_task(name="imports.process_export_job")
def run_export_job(job_id: int) -> None:
    process_export_job(job_id)
