


## 12. Admin Configuration (courses/admin.py)

from django.contrib import admin
from django.utils.html import format_html
from .models import Universite, Filiere, Niveau, Cours, TelechargementCours, FavoriCours

@admin.register(Universite)
class UniversiteAdmin(admin.ModelAdmin):
    list_display = ['nom', 'total_filieres', 'created_at']
    search_fields = ['nom']
    list_filter = ['created_at']
    
    def total_filieres(self, obj):
        return obj.filieres.count()
    total_filieres.short_description = 'Nombre de filières'

@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ['nom', 'universite', 'total_niveaux', 'created_at']
    search_fields = ['nom', 'universite__nom']
    list_filter = ['universite', 'created_at']
    
    def total_niveaux(self, obj):
        return obj.niveaux.count()
    total_niveaux.short_description = 'Nombre de niveaux'

@admin.register(Niveau)
class NiveauAdmin(admin.ModelAdmin):
    list_display = ['nom', 'filiere', 'universite_nom', 'total_cours', 'created_at']
    search_fields = ['nom', 'filiere__nom', 'filiere__universite__nom']
    list_filter = ['nom', 'filiere__universite', 'created_at']
    
    def universite_nom(self, obj):
        return obj.filiere.universite.nom
    universite_nom.short_description = 'Université'
    
    def total_cours(self, obj):
        return obj.cours.count()
    total_cours.short_description = 'Nombre de cours'

@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = [
        'titre', 'niveau', 'type_fichier', 'taille_fichier_mb',
        'nombre_telechargements', 'is_active', 'created_at'
    ]
    search_fields = ['titre', 'description', 'professeur']
    list_filter = [
        'type_fichier', 'is_active', 'niveau__filiere__universite',
        'niveau__filiere', 'niveau', 'created_at'
    ]
    readonly_fields = ['nombre_telechargements', 'taille_fichier', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('titre', 'description', 'niveau', 'is_active')
        }),
        ('Fichier', {
            'fields': ('fichier', 'type_fichier', 'taille_fichier')
        }),
        ('Métadonnées', {
            'fields': ('auteur', 'professeur', 'semestre', 'annee_academique')
        }),
        ('Statistiques', {
            'fields': ('nombre_telechargements', 'uploaded_by', 'created_at', 'updated_at')
        }),
    )
    
    def taille_fichier_mb(self, obj):
        if obj.taille_fichier:
            return f"{obj.get_taille_fichier_mb()} MB"
        return "N/A"
    taille_fichier_mb.short_description = 'Taille'

@admin.register(TelechargementCours)
class TelechargementCoursAdmin(admin.ModelAdmin):
    list_display = ['cours', 'user', 'ip_address', 'date_telechargement']
    search_fields = ['cours__titre', 'user__username', 'ip_address']
    list_filter = ['date_telechargement', 'cours__niveau__filiere__universite']
    readonly_fields = ['date_telechargement']

@admin.register(FavoriCours)
class FavoriCoursAdmin(admin.ModelAdmin):
    list_display = ['user', 'cours', 'created_at']
    search_fields = ['user__username', 'cours__titre']
    list_filter = ['created_at']