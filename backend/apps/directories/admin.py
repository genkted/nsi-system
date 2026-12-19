from django.contrib import admin

from .models import (
    Directory,
    DirectoryAccess,
    DirectoryAttribute,
    Record,
    RecordAttributeValue,
    RecordLink,
    RecordVersion,
)


class DirectoryAttributeInline(admin.TabularInline):
    model = DirectoryAttribute
    fk_name = "directory"
    extra = 0
    fields = ("code", "name", "data_type", "is_required", "is_unique", "sort_order")


@admin.register(Directory)
class DirectoryAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "is_hierarchical", "criticality_level", "owner")
    list_filter = ("is_hierarchical", "criticality_level", "is_system")
    search_fields = ("code", "name")
    inlines = [DirectoryAttributeInline]


@admin.register(DirectoryAttribute)
class DirectoryAttributeAdmin(admin.ModelAdmin):
    list_display = ("directory", "code", "name", "data_type", "is_required")
    list_filter = ("data_type", "is_required", "is_unique")
    search_fields = ("code", "name")


@admin.register(Record)
class RecordAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "directory", "status", "version", "updated_at")
    list_filter = ("status", "directory")
    search_fields = ("code", "name")
    readonly_fields = ("uid", "path", "depth", "name_normalized", "active_code")


@admin.register(RecordVersion)
class RecordVersionAdmin(admin.ModelAdmin):
    list_display = ("record", "version", "status", "changed_by", "changed_at")
    list_filter = ("status",)
    readonly_fields = ("record", "version", "code", "name", "data", "changed_at")


@admin.register(RecordLink)
class RecordLinkAdmin(admin.ModelAdmin):
    list_display = ("source", "link_type", "target")
    list_filter = ("link_type",)


@admin.register(RecordAttributeValue)
class RecordAttributeValueAdmin(admin.ModelAdmin):
    list_display = ("record", "attribute", "value_string", "value_num", "value_date")
    list_filter = ("attribute__directory",)


@admin.register(DirectoryAccess)
class DirectoryAccessAdmin(admin.ModelAdmin):
    list_display = ("directory", "role", "level")
    list_filter = ("directory", "level", "role")
