## Models Accounts (accounts/models.py)

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    universite_preference = models.ForeignKey(
        'courses.Universite', 
        on_delete=models.SET_NULL, 
        blank=True, 
        null=True,
        help_text="Université de prédilection"
    )
    filiere_preference = models.ForeignKey(
        'courses.Filiere', 
        on_delete=models.SET_NULL, 
        blank=True, 
        null=True,
        help_text="Filière de prédilection"
    )
    date_naissance = models.DateField(blank=True, null=True)
    telephone = models.CharField(max_length=20, blank=True)
    
    # Préférences de notification
    notifications_email = models.BooleanField(default=True)
    notifications_nouveaux_cours = models.BooleanField(default=True)
    
    # Statistiques utilisateur
    total_telechargements = models.PositiveIntegerField(default=0)
    date_derniere_visite = models.DateTimeField(auto_now=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateur"
    
    def __str__(self):
        return f"Profil de {self.user.username}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()