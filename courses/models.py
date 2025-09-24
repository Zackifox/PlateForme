## Models (courses/models.py)

from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
import os

class Universite(models.Model):
    nom = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True, null=True)
    logo = models.ImageField(upload_to='universites/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['nom']
        verbose_name = "Université"
        verbose_name_plural = "Universités"
    
    def __str__(self):
        return self.nom
    
    def get_absolute_url(self):
        return reverse('courses:universite_detail', kwargs={'pk': self.pk})

class Filiere(models.Model):
    nom = models.CharField(max_length=200)
    universite = models.ForeignKey(Universite, on_delete=models.CASCADE, related_name='filieres')
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['nom']
        verbose_name = "Filière"
        verbose_name_plural = "Filières"
        unique_together = ['nom', 'universite']
    
    def __str__(self):
        return f"{self.nom} - {self.universite.nom}"
    
    def get_absolute_url(self):
        return reverse('courses:filiere_detail', kwargs={'pk': self.pk})

class Niveau(models.Model):
    NIVEAU_CHOICES = [
        ('L1', 'Licence 1'),
        ('L2', 'Licence 2'),
        ('L3', 'Licence 3'),
        ('M1', 'Master 1'),
        ('M2', 'Master 2'),
        ('D1', 'Doctorat 1'),
        ('D2', 'Doctorat 2'),
        ('D3', 'Doctorat 3'),
    ]
    
    nom = models.CharField(max_length=50, choices=NIVEAU_CHOICES)
    filiere = models.ForeignKey(Filiere, on_delete=models.CASCADE, related_name='niveaux')
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['nom']
        verbose_name = "Niveau"
        verbose_name_plural = "Niveaux"
        unique_together = ['nom', 'filiere']
    
    def __str__(self):
        return f"{self.get_nom_display()} - {self.filiere.nom}"
    
    def get_absolute_url(self):
        return reverse('courses:niveau_detail', kwargs={'pk': self.pk})

class Cours(models.Model):
    TYPE_CHOICES = [
        ('PDF', 'Document PDF'),
        ('DOC', 'Document Word'),
        ('PPT', 'Présentation PowerPoint'),
        ('VIDEO', 'Vidéo'),
        ('AUDIO', 'Audio'),
        ('AUTRE', 'Autre'),
    ]
    
    titre = models.CharField(max_length=200)
    description = models.TextField()
    niveau = models.ForeignKey(Niveau, on_delete=models.CASCADE, related_name='cours')
    fichier = models.FileField(upload_to='courses/')
    type_fichier = models.CharField(max_length=10, choices=TYPE_CHOICES, default='PDF')
    taille_fichier = models.PositiveIntegerField(help_text="Taille en bytes", blank=True, null=True)
    
    # Métadonnées
    auteur = models.CharField(max_length=200, blank=True, null=True)
    professeur = models.CharField(max_length=200, blank=True, null=True)
    semestre = models.CharField(max_length=50, blank=True, null=True)
    annee_academique = models.CharField(max_length=20, blank=True, null=True)
    
    # Statistiques
    nombre_telechargements = models.PositiveIntegerField(default=0)
    
    # Gestion
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Cours"
        verbose_name_plural = "Cours"
    
    def __str__(self):
        return f"{self.titre} - {self.niveau}"
    
    def save(self, *args, **kwargs):
        if self.fichier:
            self.taille_fichier = self.fichier.size
            # Déterminer automatiquement le type de fichier
            ext = os.path.splitext(self.fichier.name)[1].lower()
            if ext == '.pdf':
                self.type_fichier = 'PDF'
            elif ext in ['.doc', '.docx']:
                self.type_fichier = 'DOC'
            elif ext in ['.ppt', '.pptx']:
                self.type_fichier = 'PPT'
            elif ext in ['.mp4', '.avi', '.mov']:
                self.type_fichier = 'VIDEO'
            elif ext in ['.mp3', '.wav']:
                self.type_fichier = 'AUDIO'
            else:
                self.type_fichier = 'AUTRE'
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('courses:cours_detail', kwargs={'pk': self.pk})
    
    def get_taille_fichier_mb(self):
        if self.taille_fichier:
            return round(self.taille_fichier / (1024 * 1024), 2)
        return 0

class TelechargementCours(models.Model):
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, related_name='telechargements')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True, null=True)
    date_telechargement = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Téléchargement de cours"
        verbose_name_plural = "Téléchargements de cours"
    
    def __str__(self):
        return f"Téléchargement de {self.cours.titre} le {self.date_telechargement.strftime('%d/%m/%Y %H:%M')}"

class FavoriCours(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'cours']
        verbose_name = "Cours favori"
        verbose_name_plural = "Cours favoris"
    
    def __str__(self):
        return f"{self.user.username} - {self.cours.titre}"
