from django.contrib import admin
from .models import TransportPass, AgberoReport, Route, Bus


@admin.register(TransportPass)
class TransportPassAdmin(admin.ModelAdmin):
    list_display = ('user', 'pass_type', 'is_paid', 'valid_from', 'valid_to', 'created_at')
    list_filter = ('pass_type', 'is_paid', 'valid_from', 'valid_to', 'created_at')
    search_fields = ('user__username', 'pass_type')
    date_hierarchy = 'created_at'
    readonly_fields = ('qr_code',)


@admin.register(AgberoReport)
class AgberoReportAdmin(admin.ModelAdmin):
    list_display = ('reporter', 'location', 'verified', 'timestamp')
    list_filter = ('verified', 'timestamp')
    search_fields = ('reporter__username', 'location', 'description')
    date_hierarchy = 'timestamp'


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'description_summary', 'stops_summary')
    search_fields = ('name', 'description', 'stops')

    def description_summary(self, obj):
        return (obj.description[:50] + '...') if len(obj.description) > 50 else obj.description
    description_summary.short_description = 'Description'

    def stops_summary(self, obj):
        stops = obj.stops.split(',')
        return f"{len(stops)} stops"
    stops_summary.short_description = 'Stops Count'


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ('plate_number', 'route', 'driver', 'capacity')
    list_filter = ('route',)
    search_fields = ('plate_number', 'route__name', 'driver__username')
    autocomplete_fields = ('driver', 'route')

from .models import TravelUpdate

@admin.register(TravelUpdate)
class TravelUpdateAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at', 'created_by')
    search_fields = ('title', 'description')


# Custom admin branding
admin.site.site_header = "TransitPass Admin Panel"
admin.site.site_title = "TransitPass Admin"
admin.site.index_title = "Welcome to TransitPass Administration"
