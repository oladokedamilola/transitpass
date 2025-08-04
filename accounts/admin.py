from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, PassengerProfile, DriverProfile,
    IdentityRecord, IdentityVerification, LicenseRecord
)

# ========== Inline Profiles ==========
class PassengerProfileInline(admin.StackedInline):
    model = PassengerProfile
    can_delete = False
    verbose_name_plural = 'Passenger Profile'
    fk_name = 'user'

class DriverProfileInline(admin.StackedInline):
    model = DriverProfile
    can_delete = False
    verbose_name_plural = 'Driver Profile'
    fk_name = 'user'

# ========== Custom User Admin ==========
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')
    search_fields = ('username', 'email', 'role')
    ordering = ('username',)
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'profile_image')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'role', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'role', 'is_staff', 'is_active')}
        ),
    )
    inlines = [PassengerProfileInline, DriverProfileInline]
    filter_horizontal = ('groups', 'user_permissions',)

# ========== Passenger Profile Admin ==========
@admin.register(PassengerProfile)
class PassengerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'wallet_balance')
    search_fields = ('user__username', 'phone')
    list_filter = ('wallet_balance',)
    ordering = ('user__username',)

# ========== Driver Profile Admin ==========
@admin.register(DriverProfile)
class DriverProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'license_number', 'phone', 'is_license_verified_display')
    search_fields = ('user__username', 'license_number', 'phone')

    def is_license_verified_display(self, obj):
        return obj.is_license_verified
    is_license_verified_display.short_description = 'License Verified'
    is_license_verified_display.boolean = True

# ========== Identity Record Admin ==========
@admin.register(IdentityRecord)
class IdentityRecordAdmin(admin.ModelAdmin):
    list_display = ('id_type', 'id_number', 'first_name', 'last_name', 'gender', 'date_of_birth')
    search_fields = ('id_number', 'first_name', 'last_name')
    list_filter = ('id_type', 'gender')

# ========== Identity Verification Admin ==========
@admin.register(IdentityVerification)
class IdentityVerificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'id_type', 'id_number', 'verified', 'verified_at')
    search_fields = ('user__username', 'id_number')
    list_filter = ('verified', 'id_type')
    readonly_fields = ('verified_at',)

# ========== License Record Admin ==========
@admin.register(LicenseRecord)
class LicenseRecordAdmin(admin.ModelAdmin):
    list_display = ('license_number', 'status', 'first_name', 'last_name', 'gender', 'date_of_birth')
    search_fields = ('license_number', 'first_name', 'last_name', 'phone_number')
    list_filter = ('status', 'gender')
    ordering = ('license_number',)


# Custom admin branding
admin.site.site_header = "TransitPass Admin Panel"
admin.site.site_title = "TransitPass Admin"
admin.site.index_title = "Welcome to TransitPass Administration"