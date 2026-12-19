from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import Case, F, Q, Value, When

from apps.common.models import SoftDeleteModel, TimeStampedModel


class Directory(TimeStampedModel, SoftDeleteModel):
    """Справочник НСИ. Набор атрибутов задаётся метаданными."""

    class Criticality(models.TextChoices):
        LOW = "low", "Низкая"
        MEDIUM = "medium", "Средняя"
        HIGH = "high", "Высокая"
        CRITICAL = "critical", "Критическая"

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_hierarchical = models.BooleanField(default=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="owned_directories",
    )
    criticality_level = models.CharField(
        max_length=16, choices=Criticality.choices, default=Criticality.MEDIUM
    )
    criticality_score = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    criticality_calculated_at = models.DateTimeField(null=True, blank=True)
    is_system = models.BooleanField(default=False)

    class Meta:
        ordering = ["code"]
        verbose_name = "справочник"
        verbose_name_plural = "справочники"

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"


class DirectoryAttribute(TimeStampedModel):
    """Метаданные атрибута справочника."""

    class DataType(models.TextChoices):
        STRING = "string", "Строка"
        INT = "int", "Целое"
        DECIMAL = "decimal", "Дробное"
        DATE = "date", "Дата"
        BOOL = "bool", "Логический"
        ENUM = "enum", "Перечисление"
        REF = "ref", "Ссылка"

    directory = models.ForeignKey(
        Directory, on_delete=models.CASCADE, related_name="attributes"
    )
    code = models.CharField(max_length=64)
    name = models.CharField(max_length=255)
    data_type = models.CharField(
        max_length=16, choices=DataType.choices, default=DataType.STRING
    )
    is_required = models.BooleanField(default=False)
    is_unique = models.BooleanField(default=False)
    is_searchable = models.BooleanField(default=True)
    max_length = models.PositiveIntegerField(null=True, blank=True)
    min_value = models.DecimalField(max_digits=20, decimal_places=6, null=True, blank=True)
    max_value = models.DecimalField(max_digits=20, decimal_places=6, null=True, blank=True)
    regex = models.CharField(max_length=255, blank=True)
    enum_values = models.JSONField(default=list, blank=True)
    ref_directory = models.ForeignKey(
        Directory,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="referencing_attributes",
    )
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "атрибут справочника"
        verbose_name_plural = "атрибуты справочников"
        constraints = [
            models.UniqueConstraint(
                fields=["directory", "code"], name="uq_attribute_code"
            )
        ]

    def __str__(self) -> str:
        return f"{self.directory.code}.{self.code}"


class Record(TimeStampedModel, SoftDeleteModel):
    """Запись справочника: актуальное состояние."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Черновик"
        REVIEW = "review", "На проверке"
        APPROVED = "approved", "Утверждён"
        ARCHIVED = "archived", "Архив"

    uid = models.UUIDField(default=uuid4, unique=True, editable=False)
    directory = models.ForeignKey(
        Directory, on_delete=models.PROTECT, related_name="records"
    )
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="children",
    )
    code = models.CharField(max_length=64)
    name = models.CharField(max_length=512)
    name_normalized = models.CharField(max_length=512, blank=True)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.DRAFT
    )
    version = models.PositiveIntegerField(default=1)
    data = models.JSONField(default=dict, blank=True)
    path = models.CharField(max_length=512, default="/", db_index=True)
    depth = models.PositiveSmallIntegerField(default=0)
    valid_from = models.DateField(null=True, blank=True)
    valid_to = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="records_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="records_updated",
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="records_approved",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    active_code = models.GeneratedField(
        expression=Case(
            When(deleted_at__isnull=True, then=F("code")),
            default=Value(None),
        ),
        output_field=models.CharField(max_length=64),
        db_persist=True,
        null=True,
    )

    class Meta:
        ordering = ["code"]
        verbose_name = "запись"
        verbose_name_plural = "записи"
        constraints = [
            models.UniqueConstraint(
                fields=["directory", "active_code"], name="uq_record_code"
            ),
            models.CheckConstraint(
                check=Q(status__in=["draft", "review", "approved", "archived"]),
                name="ck_record_status",
            ),
        ]
        indexes = [
            models.Index(fields=["directory", "status"], name="ix_record_dir_status"),
            models.Index(fields=["directory", "name_normalized"], name="ix_record_name_norm"),
            models.Index(fields=["parent"], name="ix_record_parent"),
        ]

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"


class RecordVersion(models.Model):
    """Неизменяемый снимок утверждённой версии записи."""

    record = models.ForeignKey(
        Record, on_delete=models.CASCADE, related_name="versions"
    )
    version = models.PositiveIntegerField()
    code = models.CharField(max_length=64)
    name = models.CharField(max_length=512)
    parent_id = models.BigIntegerField(null=True, blank=True)
    data = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=16)
    valid_from = models.DateField(null=True, blank=True)
    valid_to = models.DateField(null=True, blank=True)
    change_reason = models.TextField(blank=True)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="record_versions",
    )
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        verbose_name = "версия записи"
        verbose_name_plural = "версии записей"
        constraints = [
            models.UniqueConstraint(
                fields=["record", "version"], name="uq_record_version"
            )
        ]

    def __str__(self) -> str:
        return f"{self.record.code} v{self.version}"


class RecordLink(TimeStampedModel):
    """Связь между записями (состав, аналог, материал-оборудование)."""

    class LinkType(models.TextChoices):
        COMPOSITION = "composition", "Состав"
        ANALOG = "analog", "Аналог"
        EQUIPMENT_MATERIAL = "equipment_material", "Оборудование — материал"

    source = models.ForeignKey(
        Record, on_delete=models.CASCADE, related_name="outgoing_links"
    )
    target = models.ForeignKey(
        Record, on_delete=models.CASCADE, related_name="incoming_links"
    )
    link_type = models.CharField(
        max_length=32, choices=LinkType.choices, default=LinkType.COMPOSITION
    )
    attributes = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "связь записей"
        verbose_name_plural = "связи записей"
        constraints = [
            models.UniqueConstraint(
                fields=["source", "target", "link_type"], name="uq_record_link"
            )
        ]

    def __str__(self) -> str:
        return f"{self.source_id} -{self.link_type}-> {self.target_id}"


class RecordAttributeValue(models.Model):
    """Проекция JSON-атрибутов для индексов, поиска и правил."""

    record = models.ForeignKey(
        Record, on_delete=models.CASCADE, related_name="attribute_values"
    )
    attribute = models.ForeignKey(
        DirectoryAttribute, on_delete=models.PROTECT, related_name="values"
    )
    value_string = models.CharField(max_length=512, null=True, blank=True)
    value_num = models.DecimalField(max_digits=20, decimal_places=6, null=True, blank=True)
    value_date = models.DateField(null=True, blank=True)
    value_bool = models.BooleanField(null=True, blank=True)

    class Meta:
        verbose_name = "значение атрибута"
        verbose_name_plural = "значения атрибутов"
        constraints = [
            models.UniqueConstraint(
                fields=["record", "attribute"], name="uq_record_attribute"
            )
        ]
        indexes = [
            models.Index(
                fields=["attribute", "value_string"], name="ix_attr_value_str"
            ),
            models.Index(fields=["attribute", "value_num"], name="ix_attr_value_num"),
        ]

    def __str__(self) -> str:
        return f"{self.record_id}:{self.attribute_id}"


class DirectoryAccess(TimeStampedModel):
    """Права роли на конкретный справочник."""

    class Level(models.TextChoices):
        READ = "read", "Чтение"
        EDIT = "edit", "Редактирование"
        APPROVE = "approve", "Утверждение"
        ADMIN = "admin", "Администрирование"

    directory = models.ForeignKey(
        Directory, on_delete=models.CASCADE, related_name="access_rules"
    )
    role = models.ForeignKey(
        "accounts.Role", on_delete=models.CASCADE, related_name="directory_access"
    )
    level = models.CharField(max_length=16, choices=Level.choices, default=Level.READ)

    class Meta:
        verbose_name = "доступ к справочнику"
        verbose_name_plural = "доступы к справочникам"
        constraints = [
            models.UniqueConstraint(
                fields=["directory", "role"], name="uq_directory_role"
            )
        ]

    def __str__(self) -> str:
        return f"{self.directory.code}:{self.role.code}={self.level}"
