from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Category, Grievance, ActionLog, Notification

class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Role Info', {'fields': ('role', 'department_name', 'phone_number')}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')

class ActionLogInline(admin.TabularInline):
    model = ActionLog
    extra = 0
    readonly_fields = ('action_type', 'old_status', 'new_status', 'notes', 'user', 'created_at')

class GrievanceAdmin(admin.ModelAdmin):
    list_display = ('complaint_id', 'title', 'student', 'category', 'priority', 'status', 'location', 'created_at')
    list_filter = ('status', 'priority', 'category')
    search_fields = ('complaint_id', 'title', 'description', 'student__username', 'location')
    inlines = [ActionLogInline]
    readonly_fields = ('complaint_id', 'ai_predicted_priority', 'ai_confidence', 'ai_reasoning', 'created_at', 'updated_at')

admin.site.register(User, CustomUserAdmin)
admin.site.register(Category)
admin.site.register(Grievance, GrievanceAdmin)
admin.site.register(ActionLog)
admin.site.register(Notification)
