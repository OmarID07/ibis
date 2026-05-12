from django.db import models


class Stream(models.Model):
    STREAM_TYPES = [
        ("tv", "TV"),
        ("radio", "Radio"),
    ]

    REGIONS = [
        ("africa", "Africa"),
        ("asia", "Asia"),
        ("europe", "Europe"),
        ("north_america", "North America"),
        ("south_america", "South America"),
        ("oceania", "Oceania"),
        ("middle_east", "Middle East"),
    ]

    name = models.CharField(max_length=120)
    stream_type = models.CharField(max_length=10, choices=STREAM_TYPES)
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    region = models.CharField(max_length=20, choices=REGIONS, blank=True)
    language = models.CharField(max_length=50, blank=True)
    genre = models.CharField(max_length=100, blank=True, help_text="e.g., News, Music, Talk, Sports")
    description = models.TextField(blank=True)
    stream_url = models.URLField()
    website_url = models.URLField(blank=True)
    poster_image = models.ImageField(upload_to="green_garden/streams/", blank=True, null=True)
    logo_url = models.URLField(blank=True, help_text="External logo URL")
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    listeners_count = models.PositiveIntegerField(default=0, help_text="Approximate listener count")
    bitrate = models.CharField(max_length=20, blank=True, help_text="e.g., 128kbps")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["region", "country", "display_order", "name"]

    def __str__(self):
        return f"{self.name} - {self.country} ({self.stream_type})"


class Host(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="green_garden/hosts/", blank=True, null=True)
    email = models.EmailField(blank=True)
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Show(models.Model):
    title = models.CharField(max_length=160)
    summary = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to="green_garden/shows/", blank=True, null=True)
    host = models.ForeignKey(Host, on_delete=models.SET_NULL, null=True, blank=True)
    category = models.CharField(max_length=80, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title


class Episode(models.Model):
    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name="episodes")
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    air_date = models.DateField(blank=True, null=True)
    duration_minutes = models.PositiveIntegerField(blank=True, null=True)
    media_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-air_date", "title"]

    def __str__(self):
        return f"{self.show.title} - {self.title}"


class Schedule(models.Model):
    DAYS = [
        ("mon", "Monday"),
        ("tue", "Tuesday"),
        ("wed", "Wednesday"),
        ("thu", "Thursday"),
        ("fri", "Friday"),
        ("sat", "Saturday"),
        ("sun", "Sunday"),
    ]

    day_of_week = models.CharField(max_length=3, choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    show = models.ForeignKey(Show, on_delete=models.CASCADE)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["day_of_week", "start_time"]

    def __str__(self):
        return f"{self.get_day_of_week_display()} - {self.show.title}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.email})"
