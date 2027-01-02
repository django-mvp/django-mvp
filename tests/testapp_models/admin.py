"""Admin registrations for the test models."""

from django.contrib import admin

from mvp.site_settings import SiteSettingsAdmin

from .models import ExampleSiteSettings

admin.site.register(ExampleSiteSettings, SiteSettingsAdmin)
