from django.db import models


class BookletCode(models.Model):
    STATUS_CHOICES = [
        ('NOT_TAKEN', 'Not Taken'),
        ('TAKEN', 'Taken'),
    ]
    code = models.CharField(max_length=5, unique=True, db_index=True)
    user_name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=20)
    city = models.CharField(max_length=100)
    booklet_type = models.CharField(max_length=20, default='GENERAL')
    booklet_status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='NOT_TAKEN')
    taken_by = models.CharField(max_length=100, blank=True, null=True)
    taken_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} - {self.user_name}"
