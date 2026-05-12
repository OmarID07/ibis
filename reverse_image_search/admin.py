from django.contrib import admin


from .models import ReverseSearchQuery

@admin.register(ReverseSearchQuery)
class ReverseSearchQueryAdmin(admin.ModelAdmin):
	list_display = ('id', 'uploaded_at', 'originator', 'first_posted')
	search_fields = ('originator', 'first_posted')
