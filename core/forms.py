from django import forms
from django.core.validators import MinValueValidator
from datetime import date
from .models import Student, Expense, FieldJournal

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['nom', 'quartier', 'ville', 'age', 'sexe', 'niveau_scolaire', 'type_campus']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Entrez votre nom complet'}),
            'quartier': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Entrez votre quartier de résidence'}),
            'ville': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Entrez votre ville de résidence'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'min': '15', 'max': '50'}),
            'sexe': forms.Select(attrs={'class': 'form-control'}),
            'niveau_scolaire': forms.Select(attrs={'class': 'form-control'}),
            'type_campus': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def clean_nom(self):
        nom = self.cleaned_data.get('nom')
        if nom:
            return nom.strip().title()
        return nom
    
    def clean_quartier(self):
        quartier = self.cleaned_data.get('quartier')
        if quartier:
            return quartier.strip().title()
        return quartier
    
    def clean_ville(self):
        ville = self.cleaned_data.get('ville')
        if ville:
            return ville.strip().title()
        return ville

class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['type_depense', 'montant', 'date_depense', 'description', 'lieu', 'photo_justificative']
        widgets = {
            'type_depense': forms.Select(attrs={'class': 'form-control'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'date_depense': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description détaillée de la dépense...'}),
            'lieu': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Lieu exact de la dépense'}),
            'photo_justificative': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }

    def clean_date_depense(self):
        date_depense = self.cleaned_data.get('date_depense')
        if date_depense and date_depense > date.today():
            raise forms.ValidationError("La date de dépense ne peut pas être dans le futur.")
        return date_depense

class FieldJournalForm(forms.ModelForm):
    class Meta:
        model = FieldJournal
        fields = ['contenu', 'observations']
        widgets = {
            'contenu': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Décrivez vos observations du terrain...'}),
            'observations': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Observations supplémentaires...'}),
        }
