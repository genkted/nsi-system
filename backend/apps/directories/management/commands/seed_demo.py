"""Создаёт роли, демо-справочники и записи. Идемпотентна."""

import os

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import Role, User
from apps.directories.models import (
    Directory,
    DirectoryAccess,
    DirectoryAttribute,
    Record,
)
from apps.directories.services import approve_record, save_record
from apps.quality.models import QualityRule

ROLES = [
    ("admin", "Администратор"),
    ("steward", "Владелец справочника"),
    ("analyst", "Аналитик"),
    ("integrator", "Интегратор"),
]


class Command(BaseCommand):
    help = "Наполняет систему демонстрационными данными"

    def handle(self, *args, **options):
        with transaction.atomic():
            roles = self._seed_roles()
            admin = self._seed_admin(roles["admin"])
            steward = self._seed_user("steward", "steward123", roles["steward"])
            self._seed_user("analyst", "analyst123", roles["analyst"])
            materials = self._seed_materials(admin)
            products = self._seed_products(admin, materials)
            equipment = self._seed_equipment(admin)
            self._seed_access(materials, products, roles)
            self._seed_quality_rules(materials, products, admin)
            self._seed_records(admin, materials, products, equipment)
            _ = steward
        self.stdout.write(self.style.SUCCESS("Демо-данные готовы. Логин: admin / admin123"))

    # ------------------------------------------------------------------ users
    def _seed_roles(self) -> dict[str, Role]:
        result = {}
        for code, name in ROLES:
            role, _ = Role.objects.get_or_create(code=code, defaults={"name": name})
            result[code] = role
        return result

    def _seed_admin(self, admin_role: Role) -> User:
        username = os.getenv("SEED_ADMIN_USERNAME", "admin")
        email = os.getenv("SEED_ADMIN_EMAIL", "admin@example.com")
        password = os.getenv("SEED_ADMIN_PASSWORD", "admin123")
        user, created = User.objects.get_or_create(
            username=username,
            defaults={"email": email, "is_staff": True, "is_superuser": True},
        )
        if created:
            user.set_password(password)
            user.save()
        user.is_staff = True
        user.is_superuser = True
        user.save(update_fields=["is_staff", "is_superuser"])
        user.roles.add(admin_role)
        return user

    def _seed_user(self, username: str, password: str, role: Role) -> User:
        user, created = User.objects.get_or_create(
            username=username, defaults={"email": f"{username}@example.com"}
        )
        if created:
            user.set_password(password)
            user.save()
        user.roles.add(role)
        return user

    # ------------------------------------------------------------- directories
    def _directory(self, code: str, name: str, **defaults) -> Directory:
        directory, _ = Directory.objects.get_or_create(
            code=code, defaults={"name": name, **defaults}
        )
        return directory

    def _attribute(self, directory: Directory, code: str, name: str, **defaults):
        DirectoryAttribute.objects.get_or_create(
            directory=directory, code=code, defaults={"name": name, **defaults}
        )

    def _seed_materials(self, owner: User) -> Directory:
        directory = self._directory(
            "materials",
            "Материалы",
            description="Металлургическое сырьё, стали, чугуны, сплавы",
            is_hierarchical=True,
            owner=owner,
            is_system=True,
        )
        self._attribute(directory, "grade", "Марка", is_required=True, is_unique=True)
        self._attribute(
            directory, "density", "Плотность, г/см³", data_type="decimal", min_value=1,
            max_value=20,
        )
        self._attribute(
            directory,
            "gost",
            "ГОСТ",
            regex=r"^ГОСТ\s?\d+(-\d{2,4})?$",
            is_searchable=True,
        )
        self._attribute(directory, "carbon", "Углерод, %", data_type="decimal", min_value=0, max_value=5)
        return directory

    def _seed_products(self, owner: User, materials: Directory) -> Directory:
        directory = self._directory(
            "products",
            "Продукция",
            description="Готовый прокат и изделия",
            is_hierarchical=True,
            owner=owner,
        )
        self._attribute(
            directory,
            "profile",
            "Профиль",
            data_type="enum",
            enum_values=["лист", "труба", "сортовой прокат", "балка"],
            is_required=True,
        )
        self._attribute(
            directory,
            "steel_grade",
            "Марка стали",
            data_type="ref",
            ref_directory=materials,
            is_required=True,
        )
        self._attribute(directory, "gost", "ГОСТ", regex=r"^ГОСТ\s?\d+(-\d{2,4})?$")
        self._attribute(
            directory, "length_mm", "Длина, мм", data_type="int", min_value=1, max_value=25000
        )
        return directory

    def _seed_equipment(self, owner: User) -> Directory:
        directory = self._directory(
            "equipment",
            "Оборудование",
            description="Основное технологическое оборудование",
            owner=owner,
        )
        self._attribute(directory, "model", "Модель", is_required=True)
        self._attribute(directory, "manufacturer", "Производитель")
        self._attribute(directory, "commissioned_at", "Дата ввода", data_type="date")
        return directory

    def _seed_access(self, materials: Directory, products: Directory, roles: dict[str, Role]):
        DirectoryAccess.objects.get_or_create(
            directory=materials, role=roles["steward"], defaults={"level": "edit"}
        )
        DirectoryAccess.objects.get_or_create(
            directory=materials, role=roles["analyst"], defaults={"level": "read"}
        )
        DirectoryAccess.objects.get_or_create(
            directory=products, role=roles["steward"], defaults={"level": "edit"}
        )
        DirectoryAccess.objects.get_or_create(
            directory=products, role=roles["analyst"], defaults={"level": "read"}
        )

    def _seed_quality_rules(self, materials: Directory, products: Directory, owner: User):
        rules = [
            (
                materials,
                "materials-grade-required",
                "Марка обязательна",
                "required",
                {"attribute": "grade"},
                "critical",
            ),
            (
                materials,
                "materials-density-range",
                "Плотность в пределах 6–9",
                "range",
                {"attribute": "density", "min": 6, "max": 9},
                "warning",
            ),
            (
                materials,
                "materials-gost-format",
                "Формат ГОСТ",
                "format",
                {"attribute": "gost", "regex": r"^ГОСТ\s?\d+(-\d{2,4})?$"},
                "error",
            ),
            (
                products,
                "products-profile-required",
                "Профиль обязателен",
                "required",
                {"attribute": "profile"},
                "critical",
            ),
            (
                products,
                "products-steel-reference",
                "Марка стали существует",
                "reference",
                {"attribute": "steel_grade", "directory": "materials"},
                "error",
            ),
            (
                products,
                "products-length-positive",
                "Длина положительная",
                "range",
                {"attribute": "length_mm", "min": 1, "max": 25000},
                "warning",
            ),
        ]
        for directory, code, name, rule_type, config, severity in rules:
            QualityRule.objects.get_or_create(
                directory=directory,
                code=code,
                defaults={
                    "name": name,
                    "rule_type": rule_type,
                    "config": config,
                    "severity": severity,
                    "created_by": owner,
                },
            )

    # ----------------------------------------------------------------- records
    def _record(self, directory, code, name, data, parent=None, status="draft", actor=None):
        record = Record.objects.alive().filter(directory=directory, code=code).first()
        if record:
            return record
        record = Record(
            directory=directory,
            parent=parent,
            code=code,
            name=name,
            data=data,
            created_by=actor,
            updated_by=actor,
        )
        save_record(record, actor=actor)
        if status == "approved":
            approve_record(record, actor=actor)
        elif status == "review":
            record.status = Record.Status.REVIEW
            record.save(update_fields=["status", "updated_at"])
        return record

    def _seed_records(self, actor, materials: Directory, products: Directory, equipment: Directory):
        steels = self._record(
            materials,
            "ST-GROUP",
            "Стали",
            {"grade": "Стали", "gost": "ГОСТ 1050-2013"},
            status="approved",
            actor=actor,
        )
        steel20 = self._record(
            materials,
            "ST-20",
            "Сталь 20",
            {"grade": "20", "density": 7.85, "gost": "ГОСТ 1050-2013", "carbon": 0.2},
            parent=steels,
            status="approved",
            actor=actor,
        )
        self._record(
            materials,
            "ST-45",
            "Сталь 45",
            {"grade": "45", "density": 7.82, "gost": "ГОСТ 1050-2013", "carbon": 0.45},
            parent=steels,
            status="review",
            actor=actor,
        )
        self._record(
            materials,
            "CH-SCH20",
            "Чугун СЧ20",
            {"grade": "СЧ20", "density": 7.2, "gost": "ГОСТ 1412-85", "carbon": 3.4},
            status="draft",
            actor=actor,
        )
        self._record(
            materials,
            "AL-AD0",
            "Алюминий АД0",
            {"grade": "АД0", "density": 2.7, "gost": "ГОСТ 4784-2019", "carbon": 0},
            status="approved",
            actor=actor,
        )
        self._record(
            products,
            "PRD-SHEET-20",
            "Лист горячекатаный 20",
            {
                "profile": "лист",
                "steel_grade": steel20.code,
                "gost": "ГОСТ 19903-2015",
                "length_mm": 6000,
            },
            status="approved",
            actor=actor,
        )
        self._record(
            products,
            "PRD-PIPE-45",
            "Труба бесшовная 45",
            {
                "profile": "труба",
                "steel_grade": "ST-45",
                "gost": "ГОСТ 8732-78",
                "length_mm": 12000,
            },
            status="draft",
            actor=actor,
        )
        self._record(
            equipment,
            "EQ-BLAST-1",
            "Доменная печь №1",
            {
                "model": "ДП-1",
                "manufacturer": "Уралмаш",
                "commissioned_at": "2010-05-01",
            },
            status="approved",
            actor=actor,
        )
