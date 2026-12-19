import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Role, User
from apps.directories.models import Directory, DirectoryAttribute


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin(db):
    user = User.objects.create_user(
        username="admin", password="admin123", is_staff=True, is_superuser=True
    )
    role, _ = Role.objects.get_or_create(code="admin", defaults={"name": "Администратор"})
    user.roles.add(role)
    return user


@pytest.fixture
def auth_client(api_client, admin):
    api_client.force_authenticate(user=admin)
    return api_client


@pytest.fixture
def materials(db, admin):
    directory = Directory.objects.create(
        code="materials", name="Материалы", is_hierarchical=True, owner=admin
    )
    DirectoryAttribute.objects.create(
        directory=directory, code="grade", name="Марка", is_required=True
    )
    DirectoryAttribute.objects.create(
        directory=directory,
        code="density",
        name="Плотность",
        data_type="decimal",
    )
    return directory
