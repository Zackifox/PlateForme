## urls.py principal

# uett_plateforme/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('courses.urls')),
    path('accounts/', include('accounts.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
```

## 4. Models (courses/models.py)
```python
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
```

## 5. Views (courses/views.py)
```python
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, Http404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView
from django.db.models import Sum
import os
import mimetypes

from .models import Universite, Filiere, Niveau, Cours, TelechargementCours, FavoriCours
from .forms import CoursForm, UniversiteForm, FiliereForm, NiveauForm

# Fonction utilitaire pour vérifier si l'utilisateur est admin
def is_admin(user):
    return user.is_staff or user.is_superuser

# Page d'accueil
def home(request):
    # Recherche
    query = request.GET.get('q', '')
    universites = Universite.objects.all()
    
    if query:
        # Recherche dans les cours
        cours_results = Cours.objects.filter(
            Q(titre__icontains=query) |
            Q(description__icontains=query) |
            Q(professeur__icontains=query) |
            Q(niveau__nom__icontains=query) |
            Q(niveau__filiere__nom__icontains=query) |
            Q(niveau__filiere__universite__nom__icontains=query),
            is_active=True
        ).select_related('niveau__filiere__universite')[:10]
        
        # Recherche dans les universités
        universites = universites.filter(nom__icontains=query)
    else:
        cours_results = []
    
    # Statistiques pour la page d'accueil
    stats = {
        'total_universites': Universite.objects.count(),
        'total_filieres': Filiere.objects.count(),
        'total_niveaux': Niveau.objects.count(),
        'total_cours': Cours.objects.filter(is_active=True).count(),
        'total_telechargements': TelechargementCours.objects.count(),
    }
    
    # Cours populaires (les plus téléchargés)
    cours_populaires = Cours.objects.filter(is_active=True).order_by('-nombre_telechargements')[:6]
    
    # Cours récents
    cours_recents = Cours.objects.filter(is_active=True).order_by('-created_at')[:6]
    
    context = {
        'universites': universites,
        'cours_results': cours_results,
        'cours_populaires': cours_populaires,
        'cours_recents': cours_recents,
        'query': query,
        'stats': stats,
    }
    return render(request, 'home.html', context)

# Liste des universités
def universite_list(request):
    universites = Universite.objects.annotate(
        total_cours=Count('filieres__niveaux__cours', filter=Q(filieres__niveaux__cours__is_active=True))
    ).order_by('nom')
    
    paginator = Paginator(universites, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'courses/universite_list.html', {
        'page_obj': page_obj,
        'universites': page_obj
    })

# Détail d'une université
def universite_detail(request, pk):
    universite = get_object_or_404(Universite, pk=pk)
    filieres = universite.filieres.annotate(
        total_cours=Count('niveaux__cours', filter=Q(niveaux__cours__is_active=True))
    ).order_by('nom')
    
    return render(request, 'courses/universite_detail.html', {
        'universite': universite,
        'filieres': filieres
    })

# Détail d'une filière
def filiere_detail(request, pk):
    filiere = get_object_or_404(Filiere, pk=pk)
    niveaux = filiere.niveaux.annotate(
        total_cours=Count('cours', filter=Q(cours__is_active=True))
    ).order_by('nom')
    
    return render(request, 'courses/filiere_detail.html', {
        'filiere': filiere,
        'niveaux': niveaux
    })

# Détail d'un niveau
def niveau_detail(request, pk):
    niveau = get_object_or_404(Niveau, pk=pk)
    cours_list = niveau.cours.filter(is_active=True).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(cours_list, 10)
    page_number = request.GET.get('page')
    cours = paginator.get_page(page_number)
    
    # Favoris de l'utilisateur si connecté
    user_favoris = []
    if request.user.is_authenticated:
        user_favoris = FavoriCours.objects.filter(user=request.user).values_list('cours_id', flat=True)
    
    return render(request, 'courses/niveau_detail.html', {
        'niveau': niveau,
        'cours': cours,
        'user_favoris': user_favoris
    })

# Détail d'un cours
def cours_detail(request, pk):
    cours = get_object_or_404(Cours, pk=pk, is_active=True)
    
    # Vérifier si l'utilisateur a mis ce cours en favori
    is_favoris = False
    if request.user.is_authenticated:
        is_favoris = FavoriCours.objects.filter(user=request.user, cours=cours).exists()
    
    # Cours similaires (même niveau)
    cours_similaires = Cours.objects.filter(
        niveau=cours.niveau, 
        is_active=True
    ).exclude(pk=cours.pk).order_by('-nombre_telechargements')[:4]
    
    return render(request, 'courses/cours_detail.html', {
        'cours': cours,
        'is_favoris': is_favoris,
        'cours_similaires': cours_similaires
    })

# Télécharger un cours
def telecharger_cours(request, pk):
    cours = get_object_or_404(Cours, pk=pk, is_active=True)
    
    if not cours.fichier or not os.path.exists(cours.fichier.path):
        messages.error(request, "Le fichier n'existe pas ou a été supprimé.")
        return redirect('courses:cours_detail', pk=pk)
    
    # Enregistrer le téléchargement
    ip_address = request.META.get('REMOTE_ADDR')
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    TelechargementCours.objects.create(
        cours=cours,
        user=request.user if request.user.is_authenticated else None,
        ip_address=ip_address,
        user_agent=user_agent
    )
    
    # Incrémenter le compteur de téléchargements
    cours.nombre_telechargements += 1
    cours.save()
    
    # Préparer la réponse de téléchargement
    file_path = cours.fichier.path
    file_name = os.path.basename(file_path)
    
    try:
        with open(file_path, 'rb') as file:
            response = HttpResponse(file.read(), content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{file_name}"'
            response['Content-Length'] = os.path.getsize(file_path)
            return response
    except FileNotFoundError:
        messages.error(request, "Le fichier n'a pas pu être téléchargé.")
        return redirect('courses:cours_detail', pk=pk)

# Ajouter/retirer des favoris
@login_required
def toggle_favoris(request, pk):
    cours = get_object_or_404(Cours, pk=pk, is_active=True)
    favoris, created = FavoriCours.objects.get_or_create(user=request.user, cours=cours)
    
    if not created:
        favoris.delete()
        messages.success(request, f"'{cours.titre}' retiré de vos favoris.")
    else:
        messages.success(request, f"'{cours.titre}' ajouté à vos favoris.")
    
    return redirect('courses:cours_detail', pk=pk)

# Mes favoris
@login_required
def mes_favoris(request):
    favoris = FavoriCours.objects.filter(user=request.user).select_related('cours__niveau__filiere__universite')
    
    paginator = Paginator(favoris, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'courses/mes_favoris.html', {
        'favoris': page_obj
    })

# VUES ADMINISTRATEUR

@staff_member_required
def admin_dashboard(request):
    # Statistiques générales
    stats = {
        'total_universites': Universite.objects.count(),
        'total_filieres': Filiere.objects.count(),
        'total_niveaux': Niveau.objects.count(),
        'total_cours': Cours.objects.count(),
        'cours_actifs': Cours.objects.filter(is_active=True).count(),
        'total_telechargements': TelechargementCours.objects.count(),
        'total_utilisateurs': User.objects.count(),
    }
    
    # Cours les plus téléchargés
    cours_populaires = Cours.objects.filter(is_active=True).order_by('-nombre_telechargements')[:5]
    
    # Cours récents
    cours_recents = Cours.objects.order_by('-created_at')[:5]
    
    # Téléchargements récents
    telechargements_recents = TelechargementCours.objects.select_related('cours', 'user').order_by('-date_telechargement')[:10]
    
    context = {
        'stats': stats,
        'cours_populaires': cours_populaires,
        'cours_recents': cours_recents,
        'telechargements_recents': telechargements_recents,
    }
    
    return render(request, 'courses/admin_dashboard.html', context)

# Gestion des cours - Admin
@staff_member_required
def admin_cours_list(request):
    cours_list = Cours.objects.select_related('niveau__filiere__universite').order_by('-created_at')
    
    # Filtres
    search = request.GET.get('search', '')
    if search:
        cours_list = cours_list.filter(
            Q(titre__icontains=search) |
            Q(description__icontains=search) |
            Q(professeur__icontains=search)
        )
    
    status = request.GET.get('status', '')
    if status == 'active':
        cours_list = cours_list.filter(is_active=True)
    elif status == 'inactive':
        cours_list = cours_list.filter(is_active=False)
    
    paginator = Paginator(cours_list, 20)
    page_number = request.GET.get('page')
    cours = paginator.get_page(page_number)
    
    return render(request, 'courses/admin_cours_list.html', {
        'cours': cours,
        'search': search,
        'status': status
    })

@staff_member_required
def admin_cours_add(request):
    if request.method == 'POST':
        form = CoursForm(request.POST, request.FILES)
        if form.is_valid():
            cours = form.save(commit=False)
            cours.uploaded_by = request.user
            cours.save()
            messages.success(request, 'Cours ajouté avec succès.')
            return redirect('courses:admin_cours_list')
    else:
        form = CoursForm()
    
    return render(request, 'courses/admin_cours_form.html', {
        'form': form,
        'title': 'Ajouter un cours'
    })

@staff_member_required
def admin_cours_edit(request, pk):
    cours = get_object_or_404(Cours, pk=pk)
    
    if request.method == 'POST':
        form = CoursForm(request.POST, request.FILES, instance=cours)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cours modifié avec succès.')
            return redirect('courses:admin_cours_list')
    else:
        form = CoursForm(instance=cours)
    
    return render(request, 'courses/admin_cours_form.html', {
        'form': form,
        'cours': cours,
        'title': 'Modifier le cours'
    })

@staff_member_required
def admin_cours_delete(request, pk):
    cours = get_object_or_404(Cours, pk=pk)
    
    if request.method == 'POST':
        cours.delete()
        messages.success(request, 'Cours supprimé avec succès.')
        return redirect('courses:admin_cours_list')
    
    return render(request, 'courses/admin_cours_delete.html', {'cours': cours})

# Gestion des universités - Admin
@staff_member_required
def admin_universite_list(request):
    universites = Universite.objects.annotate(
        total_filieres=Count('filieres'),
        total_cours=Count('filieres__niveaux__cours')
    ).order_by('nom')
    
    return render(request, 'courses/admin_universite_list.html', {
        'universites': universites
    })

@staff_member_required
def admin_universite_add(request):
    if request.method == 'POST':
        form = UniversiteForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Université ajoutée avec succès.')
            return redirect('courses:admin_universite_list')
    else:
        form = UniversiteForm()
    
    return render(request, 'courses/admin_universite_form.html', {
        'form': form,
        'title': 'Ajouter une université'
    })
```

## 6. Forms (courses/forms.py)
```python
from django import forms
from .models import Cours, Universite, Filiere, Niveau

class CoursForm(forms.ModelForm):
    class Meta:
        model = Cours
        fields = [
            'titre', 'description', 'niveau', 'fichier', 
            'auteur', 'professeur', 'semestre', 'annee_academique'
        ]
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'niveau': forms.Select(attrs={'class': 'form-select'}),
            'fichier': forms.FileInput(attrs={'class': 'form-control'}),
            'auteur': forms.TextInput(attrs={'class': 'form-control'}),
            'professeur': forms.TextInput(attrs={'class': 'form-control'}),
            'semestre': forms.TextInput(attrs={'class': 'form-control'}),
            'annee_academique': forms.TextInput(attrs={'class': 'form-control'}),
        }

class UniversiteForm(forms.ModelForm):
    class Meta:
        model = Universite
        fields = ['nom', 'description', 'logo']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'logo': forms.FileInput(attrs={'class': 'form-control'}),
        }

class FiliereForm(forms.ModelForm):
    class Meta:
        model = Filiere
        fields = ['nom', 'universite', 'description']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'universite': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

class NiveauForm(forms.ModelForm):
    class Meta:
        model = Niveau
        fields = ['nom', 'filiere', 'description']
        widgets = {
            'nom': forms.Select(attrs={'class': 'form-select'}),
            'filiere': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }
```

## 7. URLs (courses/urls.py)
```python
from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    # Pages publiques
    path('', views.home, name='home'),
    path('universites/', views.universite_list, name='universite_list'),
    path('universite/<int:pk>/', views.universite_detail, name='universite_detail'),
    path('filiere/<int:pk>/', views.filiere_detail, name='filiere_detail'),
    path('niveau/<int:pk>/', views.niveau_detail, name='niveau_detail'),
    path('cours/<int:pk>/telecharger/', views.telecharger_cours, name='telecharger_cours'),
    path('cours/<int:pk>/favoris/', views.toggle_favoris, name='toggle_favoris'),
    
    # Pages utilisateur connecté
    path('mes-favoris/', views.mes_favoris, name='mes_favoris'),
    
    # Pages administrateur
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/cours/', views.admin_cours_list, name='admin_cours_list'),
    path('admin/cours/add/', views.admin_cours_add, name='admin_cours_add'),
    path('admin/cours/<int:pk>/edit/', views.admin_cours_edit, name='admin_cours_edit'),
    path('admin/cours/<int:pk>/delete/', views.admin_cours_delete, name='admin_cours_delete'),
    path('admin/universites/', views.admin_universite_list, name='admin_universite_list'),
    path('admin/universites/add/', views.admin_universite_add, name='admin_universite_add'),
]
```

## 8. Models Accounts (accounts/models.py)
```python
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
```

## 9. Views Accounts (accounts/views.py)
```python
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count
from .forms import UserRegistrationForm, UserProfileForm
from .models import UserProfile
from courses.models import TelechargementCours, FavoriCours

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Votre compte a été créé avec succès!')
            return redirect('courses:home')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'registration/register.html', {'form': form})

@login_required
def profile(request):
    user_profile = request.user.profile
    
    # Statistiques de l'utilisateur
    stats = {
        'total_favoris': FavoriCours.objects.filter(user=request.user).count(),
        'total_telechargements': TelechargementCours.objects.filter(user=request.user).count(),
    }
    
    # Derniers téléchargements
    derniers_telechargements = TelechargementCours.objects.filter(
        user=request.user
    ).select_related('cours__niveau__filiere__universite').order_by('-date_telechargement')[:5]
    
    # Derniers favoris
    derniers_favoris = FavoriCours.objects.filter(
        user=request.user
    ).select_related('cours__niveau__filiere__universite').order_by('-created_at')[:5]
    
    context = {
        'user_profile': user_profile,
        'stats': stats,
        'derniers_telechargements': derniers_telechargements,
        'derniers_favoris': derniers_favoris,
    }
    
    return render(request, 'accounts/profile.html', context)

@login_required
def edit_profile(request):
    user_profile = request.user.profile
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Votre profil a été mis à jour avec succès!')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=user_profile)
    
    return render(request, 'accounts/edit_profile.html', {'form': form})

@login_required
def mes_telechargements(request):
    telechargements = TelechargementCours.objects.filter(
        user=request.user
    ).select_related('cours__niveau__filiere__universite').order_by('-date_telechargement')
    
    from django.core.paginator import Paginator
    paginator = Paginator(telechargements, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'accounts/mes_telechargements.html', {
        'telechargements': page_obj
    })
```

## 10. Forms Accounts (accounts/forms.py)
```python
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile

class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Prénom"
    )
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Nom"
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
        label="Email"
    )
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
        
        # Labels en français
        self.fields['username'].label = "Nom d'utilisateur"
        self.fields['password1'].label = "Mot de passe"
        self.fields['password2'].label = "Confirmer le mot de passe"

class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Prénom"
    )
    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label="Nom"
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
        label="Email"
    )
    
    class Meta:
        model = UserProfile
        fields = [
            'bio', 'avatar', 'universite_preference', 'filiere_preference',
            'date_naissance', 'telephone', 'notifications_email', 'notifications_nouveaux_cours'
        ]
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
            'universite_preference': forms.Select(attrs={'class': 'form-select'}),
            'filiere_preference': forms.Select(attrs={'class': 'form-select'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'notifications_email': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notifications_nouveaux_cours': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'bio': 'Biographie',
            'avatar': 'Photo de profil',
            'universite_preference': 'Université de prédilection',
            'filiere_preference': 'Filière de prédilection',
            'date_naissance': 'Date de naissance',
            'telephone': 'Téléphone',
            'notifications_email': 'Recevoir les notifications par email',
            'notifications_nouveaux_cours': 'Être notifié des nouveaux cours',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        if commit:
            # Sauvegarder les informations utilisateur
            user = profile.user
            user.first_name = self.cleaned_data['first_name']
            user.last_name = self.cleaned_data['last_name']
            user.email = self.cleaned_data['email']
            user.save()
            profile.save()
        return profile
```

## 11. URLs Accounts (accounts/urls.py)
```python
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    # Authentification
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    
    # Profil utilisateur
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('mes-telechargements/', views.mes_telechargements, name='mes_telechargements'),
    
    # Réinitialisation de mot de passe
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(template_name='registration/password_reset.html'),
         name='password_reset'),
    path('password-reset/done/',
         auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'),
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'),
         name='password_reset_confirm'),
    path('reset/done/',
         auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'),
         name='password_reset_complete'),
]
```

## 12. Admin Configuration (courses/admin.py)
```python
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
```

## 13. Installation et commandes
```bash
# Créer le projet
django-admin startproject uett_plateforme
cd uett_plateforme

# Créer les applications
python manage.py startapp courses
python manage.py startapp accounts

# Installer les dépendances
pip install -r requirements.txt

# Créer et appliquer les migrations
python manage.py makemigrations
python manage.py migrate

# Créer un superutilisateur
python manage.py createsuperuser

# Collecter les fichiers statiques
python manage.py collectstatic

# Démarrer le serveur
python manage.py runserver
```

## 14. Commandes utiles
```python
# Management command pour créer des données de test
# courses/management/commands/create_test_data.py

from django.core.management.base import BaseCommand
from courses.models import Universite, Filiere, Niveau, Cours
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Créer des données de test'
    
    def handle(self, *args, **options):
        # Créer des universités
        uy1, created = Universite.objects.get_or_create(
            nom="Université de Yaoundé I",
            defaults={'description': 'Université publique du Cameroun'}
        )
        
        uy2, created = Universite.objects.get_or_create(
            nom="Université de Douala",
            defaults={'description': 'Université publique du Cameroun'}
        )
        
        # Créer des filières
        info_uy1, created = Filiere.objects.get_or_create(
            nom="Informatique",
            universite=uy1,
            defaults={'description': 'Filière informatique'}
        )
        
        math_uy1, created = Filiere.objects.get_or_create(
            nom="Mathématiques",
            universite=uy1,
            defaults={'description': 'Filière mathématiques'}
        )
        
        # Créer des niveaux
        for filiere in [info_uy1, math_uy1]:
            for niveau_code in ['L1', 'L2', 'L3', 'M1', 'M2']:
                Niveau.objects.get_or_create(
                    nom=niveau_code,
                    filiere=filiere,
                    defaults={'description': f'Niveau {niveau_code}'}
                )
        
        self.stdout.write(
            self.style.SUCCESS('Données de test créées avec succès')
        )
```

Cette structure complète fournit une application Django fonctionnelle pour la plateforme UETT avec toutes les fonctionnalités demandées. Voulez-vous que je continue avec les templates HTML et Bootstrap 5 ?<int:pk>/', views.cours_detail, name='cours_detail'),
    path('cours/