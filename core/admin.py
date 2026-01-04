from django.contrib import admin
from .models import Student, Expense, FieldJournal

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('nom', 'quartier', 'age', 'sexe', 'niveau_scolaire', 'date_inscription')
    list_filter = ('sexe', 'niveau_scolaire', 'quartier')
    search_fields = ('nom', 'quartier')
    ordering = ('-date_inscription',)

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('student', 'type_depense', 'montant', 'date_depense', 'lieu', 'date_saisie')
    list_filter = ('type_depense', 'date_depense', 'student__quartier')
    search_fields = ('student__nom', 'lieu', 'description')
    ordering = ('-date_depense',)
    readonly_fields = ('date_saisie',)

@admin.register(FieldJournal)
class FieldJournalAdmin(admin.ModelAdmin):
    list_display = ('student', 'date_entree', 'contenu_preview')
    list_filter = ('date_entree', 'student__quartier')
    search_fields = ('student__nom', 'contenu')
    ordering = ('-date_entree',)
    
    def contenu_preview(self, obj):
        return obj.contenu[:50] + '...' if len(obj.contenu) > 50 else obj.contenu
    contenu_preview.short_description = 'Aperçu du contenu'
