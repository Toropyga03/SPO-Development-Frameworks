from django.db import models
from django.contrib.auth.models import User


def get_avatar_path(instance, filename):
    return f'avatars/{instance.user.pk}/{filename}'


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    agreement_accepted = models.BooleanField(default=False)
    avatar = models.ImageField(upload_to=get_avatar_path, blank=True, null=True)

    def __str__(self):
        return f'{self.user.username}\'s profile'
