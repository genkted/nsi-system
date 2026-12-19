import pytest
from rest_framework.exceptions import ValidationError

from apps.directories.models import Record, RecordVersion
from apps.directories.services import approve_record, save_record, submit_for_review


@pytest.mark.django_db
def test_record_save_builds_path_and_projection(materials, admin):
    parent = Record(
        directory=materials,
        code="ST-GROUP",
        name="Стали",
        data={"grade": "Стали"},
        created_by=admin,
    )
    save_record(parent, actor=admin)

    child = Record(
        directory=materials,
        code="ST-20",
        name="Сталь 20",
        parent=parent,
        data={"grade": "20", "density": 7.85},
        created_by=admin,
    )
    save_record(child, actor=admin)

    assert parent.path == f"/{parent.pk}/"
    assert child.path == f"/{parent.pk}/{child.pk}/"
    assert child.depth == 1
    assert child.name_normalized == "сталь 20"
    assert child.attribute_values.count() == 2


@pytest.mark.django_db
def test_approval_creates_snapshot_and_increments_version(materials, admin):
    record = Record(
        directory=materials,
        code="ST-45",
        name="Сталь 45",
        data={"grade": "45"},
        created_by=admin,
    )
    save_record(record, actor=admin)
    submit_for_review(record, actor=admin)
    approve_record(record, actor=admin)

    assert record.status == Record.Status.APPROVED
    assert RecordVersion.objects.filter(record=record).count() == 1

    record.name = "Сталь 45 (обновлено)"
    record.save()
    approve_record(record, actor=admin)

    assert record.version == 2
    assert RecordVersion.objects.filter(record=record).count() == 2


@pytest.mark.django_db
def test_maker_checker_blocks_self_approval(materials, admin):
    from apps.accounts.models import User

    steward = User.objects.create_user(username="steward", password="steward123")
    record = Record(
        directory=materials,
        code="ST-MC",
        name="Сталь МК",
        data={"grade": "МК", "density": 7.8},
        created_by=steward,
    )
    save_record(record, actor=steward)
    submit_for_review(record, actor=steward)

    with pytest.raises(ValidationError):
        approve_record(record, actor=steward)

    approve_record(record, actor=admin)
    assert record.status == Record.Status.APPROVED
    assert record.approved_by_id == admin.id


@pytest.mark.django_db
def test_duplicate_code_rejected(materials, admin):
    first = Record(
        directory=materials, code="A", name="A", data={"grade": "A"}, created_by=admin
    )
    save_record(first, actor=admin)
    second = Record(
        directory=materials, code="A", name="A2", data={"grade": "B"}, created_by=admin
    )
    with pytest.raises(Exception):
        save_record(second, actor=admin)


@pytest.mark.django_db
def test_critical_issue_blocks_approval(materials, admin):
    from apps.quality.models import QualityRule
    from apps.quality.services import run_validation

    record = Record(
        directory=materials,
        code="ST-50",
        name="Сталь 50",
        data={"grade": "50", "density": 7.8},
        created_by=admin,
    )
    save_record(record, actor=admin)

    QualityRule.objects.create(
        directory=materials,
        code="density-check",
        name="Плотность не меньше 8",
        rule_type="range",
        config={"attribute": "density", "min": 8},
        severity="critical",
    )
    run = run_validation(materials, actor=admin)
    assert run.issues_count == 1

    with pytest.raises(ValidationError):
        approve_record(record, actor=admin)
