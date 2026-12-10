from django.contrib import admin

from .models import Application, Draft, Event, Offer, Profile


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ["title", "company_name", "contract_type", "deadline", "created_at"]
    list_filter = ["contract_type", "work_mode", "apply_channel"]
    search_fields = ["title", "company_name", "raw_text"]


class EventInline(admin.TabularInline):
    model = Event
    extra = 0


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ["offer", "status", "applied_at", "updated_at"]
    list_filter = ["status"]
    inlines = [EventInline]


@admin.register(Draft)
class DraftAdmin(admin.ModelAdmin):
    list_display = ["offer", "kind", "status", "updated_at"]
    list_filter = ["kind", "status"]


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["full_name", "email"]
