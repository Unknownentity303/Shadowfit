from django.contrib import admin
from .models import UserProfile, Workout, Progress, ProteinLog


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'gender', 'height', 'weight', 'fitness_goal', 'bmi', 'calorie_requirement', 'protein_goal', 'xp', 'level_display')
    list_filter = ('gender', 'fitness_goal', 'activity_level')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('bmi', 'calorie_requirement', 'protein_goal')

    @admin.display(description='Level')
    def level_display(self, obj):
        return obj.get_level()


@admin.register(Workout)
class WorkoutAdmin(admin.ModelAdmin):
    list_display = ('user', 'workout_name', 'workout_type', 'date', 'status')
    list_filter = ('status', 'workout_type', 'date')
    search_fields = ('user__username', 'workout_name')
    list_editable = ('status',)
    date_hierarchy = 'date'


@admin.register(Progress)
class ProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'weight', 'date', 'notes')
    list_filter = ('date',)
    search_fields = ('user__username',)
    date_hierarchy = 'date'


@admin.register(ProteinLog)
class ProteinLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'grams', 'date')
    list_filter = ('date',)
    search_fields = ('user__username',)
    date_hierarchy = 'date'
