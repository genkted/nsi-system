import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.directories.models import Record
from apps.directories.services import save_record
from apps.imports.models import ImportJob
from apps.imports.services import process_import_job
from apps.quality.models import DuplicateCandidate
from apps.quality.services import find_duplicates


@pytest.mark.django_db
def test_csv_import_creates_records(settings, tmp_path, materials, admin):
    settings.MEDIA_ROOT = tmp_path
    content = (
        "code;name;grade;density\n"
        "ST-99;Сталь 99;99;7.9\n"
        "ST-BAD;Плохая;;7.9\n"
    ).encode("utf-8-sig")
    job = ImportJob.objects.create(
        directory=materials,
        source_file=SimpleUploadedFile("materials.csv", content),
        dry_run=False,
        created_by=admin,
    )

    process_import_job(job.id)
    job.refresh_from_db()

    assert job.status == ImportJob.Status.DONE
    assert job.success_rows == 1
    assert job.error_rows == 1
    assert Record.objects.alive().filter(directory=materials, code="ST-99").exists()
    assert not Record.objects.alive().filter(directory=materials, code="ST-BAD").exists()
    assert job.report_file


@pytest.mark.django_db
def test_duplicate_candidates_are_found(materials, admin):
    save_record(
        Record(
            directory=materials,
            code="A1",
            name="Сталь 20",
            data={"grade": "20", "density": 7.8},
            created_by=admin,
        ),
        actor=admin,
    )
    save_record(
        Record(
            directory=materials,
            code="A2",
            name="Сталь  20",
            data={"grade": "20Х", "density": 7.8},
            created_by=admin,
        ),
        actor=admin,
    )

    created = find_duplicates(materials)

    assert created == 1
    candidate = DuplicateCandidate.objects.get()
    assert candidate.score >= 0.85
