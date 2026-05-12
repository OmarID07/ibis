from django.db import models


class ReverseSearchQuery(models.Model):
	image = models.ImageField(upload_to='reverse_search/')
	uploaded_at = models.DateTimeField(auto_now_add=True)
	originator = models.CharField(max_length=255, blank=True, null=True)
	first_posted = models.CharField(max_length=255, blank=True, null=True)
	platforms = models.TextField(blank=True, null=True)  # JSON or comma-separated

	def __str__(self):
		return f"ReverseSearchQuery {self.id} - {self.uploaded_at}"
