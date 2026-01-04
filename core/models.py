from django.db import models
from django.core.validators import MinValueValidator
from datetime import date

class Student(models.Model):
    SEX_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    LEVEL_CHOICES = [
        ('L1', 'Licence 1'),
        ('L2', 'Licence 2'),
        ('L3', 'Licence 3'),
        ('M1', 'Master 1'),
        ('M2', 'Master 2'),
        ('D', 'Doctorat'),
    ]
    
    CAMPUS_CHOICES = [
        ('PUBLIC', 'Public'),
        ('PRIVE', 'Privé'),
        ('MIXTE', 'Mixte'),
    ]
    
    nom = models.CharField(max_length=100, verbose_name="Nom complet")
    quartier = models.CharField(max_length=100, verbose_name="Quartier de résidence")
    ville = models.CharField(max_length=100, default='Abidjan', verbose_name="Ville de résidence")
    age = models.PositiveIntegerField(verbose_name="Âge")
    sexe = models.CharField(max_length=1, choices=SEX_CHOICES, verbose_name="Sexe")
    niveau_scolaire = models.CharField(max_length=2, choices=LEVEL_CHOICES, verbose_name="Niveau d'études")
    type_campus = models.CharField(max_length=10, choices=CAMPUS_CHOICES, default='PUBLIC', verbose_name="Type de campus")
    date_inscription = models.DateTimeField(auto_now_add=True, verbose_name="Date d'inscription")
    
    class Meta:
        verbose_name = "Étudiant"
        verbose_name_plural = "Étudiants"
    
    def save(self, *args, **kwargs):
        # Normalisation des champs pour cohérence
        self.nom = self.nom.strip().title()
        self.quartier = self.quartier.strip().title()
        self.ville = self.ville.strip().title()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.nom} - {self.quartier}, {self.ville}"

class Expense(models.Model):
    EXPENSE_TYPES = [
        ('LOGEMENT', 'Logement'),
        ('ALIMENTATION', 'Alimentation'),
        ('TRANSPORT', 'Transport'),
        ('COMMUNICATION', 'Communication'),
        ('SANTE', 'Santé'),
        ('EDUCATION', 'Éducation'),
        ('VETEMENTS', 'Vêtements'),
        ('LOISIRS', 'Loisirs'),
        ('AUTRE', 'Autre'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name="Étudiant")
    type_depense = models.CharField(max_length=20, choices=EXPENSE_TYPES, verbose_name="Type de dépense")
    montant = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], verbose_name="Montant (FCFA)")
    date_depense = models.DateField(verbose_name="Date de la dépense")
    description = models.TextField(blank=True, verbose_name="Description supplémentaire")
    lieu = models.CharField(max_length=200, blank=True, verbose_name="Lieu de la dépense")
    photo_justificative = models.ImageField(upload_to='justificatifs/', blank=True, verbose_name="Photo justificative")
    date_saisie = models.DateTimeField(auto_now_add=True, verbose_name="Date de saisie")
    
    class Meta:
        verbose_name = "Dépense"
        verbose_name_plural = "Dépenses"
        ordering = ['-date_depense']
    
    def __str__(self):
        return f"{self.student.nom} - {self.type_depense} - {self.montant} FCFA"

class FieldJournal(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name="Étudiant")
    date_entree = models.DateField(auto_now_add=True, verbose_name="Date")
    contenu = models.TextField(verbose_name="Contenu du journal")
    observations = models.TextField(blank=True, verbose_name="Observations supplémentaires")
    
    class Meta:
        verbose_name = "Journal de terrain"
        verbose_name_plural = "Journaux de terrain"
        ordering = ['-date_entree']
    
    def __str__(self):
        return f"Journal de {self.student.nom} - {self.date_entree}"
