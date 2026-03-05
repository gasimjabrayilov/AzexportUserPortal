from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.models import User

from .models import Profile, ProfileImage


class ProfileImageInline(admin.TabularInline):
    model = ProfileImage
    extra = 0


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0


try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    inlines = [ProfileInline]


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "full_name", "company_name", "phone")
    search_fields = ("user__username", "full_name", "company_name")
    inlines = [ProfileImageInline]


@admin.register(ProfileImage)
class ProfileImageAdmin(admin.ModelAdmin):
    list_display = ("profile", "uploaded_at")
