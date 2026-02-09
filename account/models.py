from django.contrib.auth.models import AbstractUser
from django.db import models



# Create your models here.

    # this is for adding users
class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('editor', 'Editor'),
        ('viewer', 'Viewer'),
    ]

    # If you want to use role, you can keep it
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='admin')
    
    # Profile picture field
    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, blank=True)

    # You don't need to manually define username, first_name, last_name, email, password,
    # because AbstractUser already provides those.

    # Required fields for user creation
    REQUIRED_FIELDS = ['first_name', 'last_name', 'email', 'role']

    def __str__(self):
        return self.username  # 'username' is inherited from AbstractUser
    
    def get_profile_picture_url(self):
        """Return profile picture URL or default"""
        if self.profile_picture and hasattr(self.profile_picture, 'url'):
            return self.profile_picture.url
        return '/static/kaiadmin-lite-1.2.0/assets/img/profile.jpg'
    
