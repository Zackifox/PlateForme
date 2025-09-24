## 5. Views (courses/views.py)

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
from django.contrib.auth.models import User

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