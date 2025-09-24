## Forms (courses/forms.py)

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
