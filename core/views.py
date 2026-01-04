from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count, Avg, StdDev, Sum, Max, Min, Q
from django.db.models.functions import ExtractMonth, ExtractYear
from django.utils.timezone import now
import statistics
from .models import Student, Expense, FieldJournal
from .forms import StudentForm, ExpenseForm, FieldJournalForm
import json
import statistics

def home(request):
    """Page d'accueil avec présentation du projet"""
    total_students = Student.objects.count()
    total_expenses = Expense.objects.count()
    total_amount = Expense.objects.aggregate(total=Sum('montant'))['total'] or 0
    
    context = {
        'total_students': total_students,
        'total_expenses': total_expenses,
        'total_amount': total_amount,
    }
    return render(request, 'core/home.html', context)

def questionnaire(request):
    """Formulaire de saisie questionnaire pour étudiants et dépenses avec validation améliorée"""
    if request.method == 'POST':
        student_form = StudentForm(request.POST)
        expense_form = ExpenseForm(request.POST, request.FILES)
        
        # Validation personnalisée
        if student_form.is_valid() and expense_form.is_valid():
            # Vérification des doublons
            nom = student_form.cleaned_data['nom']
            quartier = student_form.cleaned_data['quartier']
            ville = student_form.cleaned_data['ville']
            age = student_form.cleaned_data['age']
            
            # Vérifier si l'étudiant existe déjà (avec normalisation)
            existing_students = Student.objects.filter(
                nom__iexact=nom.strip(),
                quartier__iexact=quartier.strip(),
                ville__iexact=ville.strip(),
                age=age
            )
            
            if existing_students.exists():
                existing_student = existing_students.first()
                # Vérifier si une dépense similaire existe
                expense_data = expense_form.cleaned_data
                similar_expenses = Expense.objects.filter(
                    student=existing_student,
                    type_depense=expense_data['type_depense'],
                    montant=expense_data['montant'],
                    date_depense=expense_data['date_depense']
                )
                
                if similar_expenses.exists():
                    messages.warning(request, 'Cette dépense semble déjà avoir été enregistrée pour cet étudiant.')
                    return render(request, 'core/questionnaire.html', {
                        'student_form': student_form,
                        'expense_form': expense_form,
                    })
                
                student = existing_student
            else:
                student = student_form.save()
            
            expense = expense_form.save(commit=False)
            expense.student = student
            expense.save()
            
            # Vérification si c'est une anomalie potentielle
            all_expenses = Expense.objects.all()
            if all_expenses.count() > 3:
                amounts = [exp.montant for exp in all_expenses]
                mean = statistics.mean(amounts)
                std = statistics.stdev(amounts) if len(amounts) > 1 else 0
                
                if std > 0 and abs(expense.montant - mean) > 2 * std:
                    messages.info(request, f'Attention : cette dépense de {expense.montant} FCFA est inhabituelle comparée à la moyenne ({mean:.0f} FCFA).')
            
            messages.success(request, 'Vos informations ont été enregistrées avec succès!')
            return redirect('questionnaire')
    else:
        student_form = StudentForm()
        expense_form = ExpenseForm()
    
    return render(request, 'core/questionnaire.html', {
        'student_form': student_form,
        'expense_form': expense_form,
    })

def dashboard(request):
    """Tableau de bord avec visualisations et détection d'anomalies"""
    expenses = Expense.objects.all()
    
    # Statistiques par type de dépense
    expenses_by_type = expenses.values('type_depense').annotate(
        total=Sum('montant'),
        count=Count('id'),
        avg=Avg('montant'),
        max_amount=Max('montant'),
        min_amount=Min('montant')
    ).order_by('-total')
    
    # Statistiques par quartier
    expenses_by_neighborhood = expenses.values('student__quartier').annotate(
        total=Sum('montant'),
        count=Count('id'),
        avg=Avg('montant'),
        max_amount=Max('montant'),
        min_amount=Min('montant')
    ).order_by('-total')
    
    # Statistiques par ville
    expenses_by_city = expenses.values('student__ville').annotate(
        total=Sum('montant'),
        count=Count('id'),
        avg=Avg('montant'),
        max_amount=Max('montant'),
        min_amount=Min('montant')
    ).order_by('-total')
    
    # Moyennes par quartier avec écart-type
    avg_by_neighborhood = expenses.values('student__quartier').annotate(
        avg=Avg('montant'),
        count=Count('id'),
        std_dev=StdDev('montant')
    ).order_by('-avg')
    
    # Tendances temporelles (série temporelle)
    temporal_trends = expenses.annotate(
        month=ExtractMonth('date_depense'),
        year=ExtractYear('date_depense')
    ).values('year', 'month').annotate(
        total=Sum('montant'),
        count=Count('id'),
        avg=Avg('montant')
    ).order_by('year', 'month')
    
    # Comparaisons quartier vs ville
    neighborhood_vs_city = []
    cities = Student.objects.values_list('ville', flat=True).distinct()
    
    for city in cities:
        city_data = expenses.filter(student__ville=city).aggregate(
            total=Sum('montant'),
            count=Count('id'),
            avg=Avg('montant')
        )
        
        neighborhoods_in_city = expenses.filter(student__ville=city).values('student__quartier').annotate(
            total=Sum('montant'),
            count=Count('id'),
            avg=Avg('montant')
        ).order_by('-total')
        
        neighborhood_vs_city.append({
            'city': city,
            'city_data': city_data,
            'neighborhoods': list(neighborhoods_in_city)
        })
    
    # Détection des anomalies
    anomalies = detect_anomalies(expenses)
    
    # Comparaisons entre quartiers
    neighborhood_comparisons = compare_neighborhoods(expenses)
    
    context = {
        'expenses_by_type': expenses_by_type,
        'expenses_by_neighborhood': expenses_by_neighborhood,
        'expenses_by_city': expenses_by_city,
        'avg_by_neighborhood': avg_by_neighborhood,
        'temporal_trends': temporal_trends,
        'neighborhood_vs_city': neighborhood_vs_city,
        'anomalies': anomalies,
        'neighborhood_comparisons': neighborhood_comparisons,
        'total_expenses': expenses.count(),
        'total_amount': expenses.aggregate(total=Sum('montant'))['total'] or 0,
    }
    return render(request, 'core/dashboard.html', context)

def detect_anomalies(expenses):
    """Détection automatique des anomalies dans les dépenses"""
    anomalies = []
    
    if not expenses.exists():
        return anomalies
    
    # Calcul des statistiques globales
    all_amounts = [exp.montant for exp in expenses]
    global_mean = statistics.mean(all_amounts)
    global_std = statistics.stdev(all_amounts) if len(all_amounts) > 1 else 0
    
    # Anomalies par montant (valeurs extrêmes)
    for expense in expenses:
        # Règle: montant > moyenne + 2*écart-type
        if global_std > 0 and abs(expense.montant - global_mean) > 2 * global_std:
            anomalies.append({
                'type': 'montant_extreme',
                'expense': expense,
                'reason': f"Montant {expense.montant} FCFA est une valeur extrême (moyenne: {global_mean:.0f} FCFA)",
                'severity': 'high' if abs(expense.montant - global_mean) > 3 * global_std else 'medium'
            })
    
    # Anomalies par type de dépense
    for exp_type in expenses.values_list('type_depense', flat=True).distinct():
        type_expenses = expenses.filter(type_depense=exp_type)
        type_amounts = [exp.montant for exp in type_expenses]
        
        if len(type_amounts) > 1:
            type_mean = statistics.mean(type_amounts)
            type_std = statistics.stdev(type_amounts)
            
            for expense in type_expenses:
                if abs(expense.montant - type_mean) > 2 * type_std:
                    anomalies.append({
                        'type': 'anomalie_type',
                        'expense': expense,
                        'reason': f"Pour {exp_type}: {expense.montant} FCFA est inhabituel (moyenne: {type_mean:.0f} FCFA)",
                        'severity': 'medium'
                    })
    
    # Doublons potentiels (même étudiant, même type, même montant, même date)
    for student in Student.objects.all():
        student_expenses = expenses.filter(student=student)
        for exp1 in student_expenses:
            for exp2 in student_expenses:
                if (exp1.id != exp2.id and 
                    exp1.type_depense == exp2.type_depense and 
                    exp1.montant == exp2.montant and 
                    exp1.date_depense == exp2.date_depense):
                    anomalies.append({
                        'type': 'doublon',
                        'expense': exp1,
                        'reason': f"Dépense similaire détectée le {exp1.date_depense}",
                        'severity': 'low'
                    })
    
    return anomalies

def compare_neighborhoods(expenses):
    """Comparaisons détaillées entre quartiers"""
    neighborhoods = expenses.values('student__quartier').distinct()
    comparisons = []
    
    neighborhood_data = {}
    for neighborhood in neighborhoods:
        hood_expenses = expenses.filter(student__quartier=neighborhood['student__quartier'])
        amounts = [exp.montant for exp in hood_expenses]
        
        neighborhood_data[neighborhood['student__quartier']] = {
            'total': sum(amounts),
            'count': len(amounts),
            'avg': statistics.mean(amounts) if amounts else 0,
            'median': statistics.median(amounts) if amounts else 0,
            'min': min(amounts) if amounts else 0,
            'max': max(amounts) if amounts else 0,
        }
    
    # Comparaisons par paires
    hood_names = list(neighborhood_data.keys())
    for i in range(len(hood_names)):
        for j in range(i + 1, len(hood_names)):
            hood1, hood2 = hood_names[i], hood_names[j]
            data1, data2 = neighborhood_data[hood1], neighborhood_data[hood2]
            
            # Différence en pourcentage
            avg_diff_pct = ((data1['avg'] - data2['avg']) / data2['avg'] * 100) if data2['avg'] > 0 else 0
            
            comparisons.append({
                'neighborhood1': hood1,
                'neighborhood2': hood2,
                'avg_diff_pct': avg_diff_pct,
                'total_diff': data1['total'] - data2['total'],
                'count_diff': data1['count'] - data2['count'],
                'higher_cost_neighborhood': hood1 if avg_diff_pct > 0 else hood2,
                'cost_difference_significant': abs(avg_diff_pct) > 20  # Plus de 20% de différence
            })
    
    return sorted(comparisons, key=lambda x: abs(x['avg_diff_pct']), reverse=True)

def field_journal(request):
    """Journal de terrain"""
    if request.method == 'POST':
        form = FieldJournalForm(request.POST)
        if form.is_valid():
            # Pour l'instant, nous utilisons le premier étudiant comme exemple
            # En pratique, vous devriez avoir un système d'authentification
            student = Student.objects.first()
            if student:
                journal = form.save(commit=False)
                journal.student = student
                journal.save()
                messages.success(request, 'Entrée de journal ajoutée avec succès!')
                return redirect('field_journal')
    else:
        form = FieldJournalForm()
    
    journals = FieldJournal.objects.all().order_by('-date_entree')
    return render(request, 'core/field_journal.html', {
        'form': form,
        'journals': journals,
    })

def guide_utilisation(request):
    """Page de guide d'utilisation"""
    return render(request, 'core/guide_utilisation.html')

def documentation(request):
    """Page de documentation technique"""
    return render(request, 'core/documentation.html')

def support(request):
    """Page de support technique"""
    return render(request, 'core/support.html')

def faq(request):
    """Page de FAQ"""
    return render(request, 'core/faq.html')

def user_guide(request):
    """Guide d'utilisation"""
    return render(request, 'core/user_guide.html')

def expenses_stats(request):
    """API pour les statistiques des dépenses (pour les graphiques)"""
    expenses = Expense.objects.all()
    
    # Données pour diagramme circulaire par type de dépense
    type_stats = expenses.values('type_depense').annotate(
        total=Sum('montant')
    ).order_by('-total')
    
    # Données pour diagramme circulaire par quartier
    neighborhood_stats = expenses.values('student__quartier').annotate(
        total=Sum('montant')
    ).order_by('-total')
    
    data = {
        'type_stats': [
            {'name': item['type_depense'], 'value': float(item['total'])}
            for item in type_stats
        ],
        'neighborhood_stats': [
            {'name': item['student__quartier'], 'value': float(item['total'])}
            for item in neighborhood_stats
        ],
    }
    
    return JsonResponse(data)

def student_export_csv(request):
    """Exporter la liste des étudiants avec leurs statistiques en CSV"""
    import csv
    from django.http import HttpResponse
    
    students = Student.objects.all().order_by('-date_inscription')
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="etudiants_ecotrack.csv"'
    
    writer = csv.writer(response)
    
    # En-têtes du CSV
    headers = [
        'Nom',
        'Quartier',
        'Âge',
        'Sexe',
        'Niveau scolaire',
        'Date inscription',
        'Nombre dépenses',
        'Montant total (FCFA)',
        'Moyenne dépense (FCFA)',
        'Ville',
        'Type campus'
    ]
    writer.writerow(headers)
    
    # Données des étudiants
    for student in students:
        expenses = Expense.objects.filter(student=student)
        total_amount = expenses.aggregate(total=Sum('montant'))['total'] or 0
        expense_count = expenses.count()
        avg_expense = total_amount / expense_count if expense_count > 0 else 0
        
        row = [
            student.nom,
            student.quartier,
            student.age,
            student.sexe,
            student.get_niveau_scolaire_display(),
            student.date_inscription.strftime('%d/%m/%Y') if student.date_inscription else '',
            expense_count,
            f"{total_amount:.0f}",
            f"{avg_expense:.0f}",
            student.ville,
            student.get_type_campus_display() if hasattr(student, 'get_type_campus_display') else getattr(student, 'type_campus', '')
        ]
        writer.writerow(row)
    
    return response

def student_list(request):
    """Liste des étudiants avec gestion CRUD"""
    students = Student.objects.all().order_by('-date_inscription')
    
    # Statistiques pour chaque étudiant
    student_stats = []
    total_expenses_count = 0
    for student in students:
        expenses = Expense.objects.filter(student=student)
        total_amount = expenses.aggregate(total=Sum('montant'))['total'] or 0
        expense_count = expenses.count()
        total_expenses_count += expense_count
        
        student_stats.append({
            'student': student,
            'total_amount': total_amount,
            'expense_count': expense_count,
            'avg_expense': total_amount / expense_count if expense_count > 0 else 0
        })
    
    context = {
        'student_stats': student_stats,
        'total_students': students.count(),
        'total_expenses_count': total_expenses_count,
        'all_expenses_count': Expense.objects.count(),  # Alternative directe
    }
    return render(request, 'core/student_list.html', context)

def student_edit(request, pk):
    """Modifier un étudiant"""
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Les informations de l\'étudiant ont été mises à jour.')
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    
    return render(request, 'core/student_edit.html', {
        'form': form,
        'student': student
    })

def student_delete(request, pk):
    """Supprimer un étudiant"""
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        student.delete()
        messages.success(request, 'L\'étudiant a été supprimé avec succès.')
        return redirect('student_list')
    
    return render(request, 'core/student_delete.html', {'student': student})

def anomalies_list(request):
    """Page dédiée aux anomalies détectées"""
    expenses = Expense.objects.all()
    anomalies = detect_anomalies(expenses)
    
    # Filtrer par type d'anomalie
    anomaly_type = request.GET.get('type', '')
    if anomaly_type:
        anomalies = [a for a in anomalies if a['type'] == anomaly_type]
    
    # Filtrer par sévérité
    severity = request.GET.get('severity', '')
    if severity:
        anomalies = [a for a in anomalies if a['severity'] == severity]
    
    context = {
        'anomalies': anomalies,
        'anomaly_types': ['montant_extreme', 'anomalie_type', 'doublon'],
        'severity_levels': ['high', 'medium', 'low'],
        'current_type': anomaly_type,
        'current_severity': severity,
    }
    return render(request, 'core/anomalies.html', context)


def comparison_view(request):
    """Page de comparaison avancée entre quartiers, villes et campus"""
    from django.db.models import Count, Avg, StdDev, Sum, Max, Min
    from django.http import HttpResponse
    import csv
    from io import StringIO
    
    # Récupération des filtres
    selected_neighborhoods = request.GET.getlist('neighborhoods', [])
    selected_villes = request.GET.getlist('villes', [])
    comparison_type = request.GET.get('type', 'quartier')
    
    # Données de base
    neighborhoods = Student.objects.values_list('quartier', flat=True).distinct()
    villes = ['Abidjan', 'Bouaké', 'Yamoussoukro']  # À adapter selon vos données
    campus_types = ['Public', 'Privé', 'Mixte']
    
    # Construction de la requête
    expenses = Expense.objects.all()
    
    # Filtrage
    if selected_neighborhoods:
        expenses = expenses.filter(student__quartier__in=selected_neighborhoods)
    
    # Préparation des données de comparaison
    comparison_data = []
    
    if comparison_type == 'quartier':
        # Comparaison par quartier
        data = expenses.values('student__quartier').annotate(
            count=Count('id'),
            avg_amount=Avg('montant'),
            total_amount=Sum('montant'),
            std_dev=StdDev('montant'),
            max_amount=Max('montant'),
            min_amount=Min('montant')
        ).order_by('-total_amount')
        
        for item in data:
            comparison_data.append({
                'name': item['student__quartier'],
                'type': 'Quartier',
                'count': item['count'],
                'avg_amount': item['avg_amount'] or 0,
                'total_amount': item['total_amount'] or 0,
                'std_dev': item['std_dev'] or 0,
                'max_amount': item['max_amount'] or 0,
                'min_amount': item['min_amount'] or 0,
                'students_count': Student.objects.filter(quartier=item['student__quartier']).count()
            })
    
    elif comparison_type == 'ville':
        # Comparaison par ville (simulation basée sur les quartiers)
        for ville in villes:
            # Simulation : associer des quartiers à des villes
            quartiers_ville = [q for q in neighborhoods if q.lower().startswith(ville[:3].lower())]
            if quartiers_ville:
                ville_data = expenses.filter(student__quartier__in=quartiers_ville).aggregate(
                    count=Count('id'),
                    avg_amount=Avg('montant'),
                    total_amount=Sum('montant'),
                    std_dev=StdDev('montant'),
                    max_amount=Max('montant'),
                    min_amount=Min('montant')
                )
                
                comparison_data.append({
                    'name': ville,
                    'type': 'Ville',
                    'count': ville_data['count'] or 0,
                    'avg_amount': ville_data['avg_amount'] or 0,
                    'total_amount': ville_data['total_amount'] or 0,
                    'std_dev': ville_data['std_dev'] or 0,
                    'max_amount': ville_data['max_amount'] or 0,
                    'min_amount': ville_data['min_amount'] or 0,
                    'students_count': Student.objects.filter(quartier__in=quartiers_ville).count()
                })
    
    elif comparison_type == 'campus':
        # Comparaison par type de campus
        for campus in campus_types:
            # Simulation : baser sur les niveaux scolaires
            campus_data = expenses.aggregate(
                count=Count('id'),
                avg_amount=Avg('montant'),
                total_amount=Sum('montant'),
                std_dev=StdDev('montant'),
                max_amount=Max('montant'),
                min_amount=Min('montant')
            )
            
            comparison_data.append({
                'name': campus,
                'type': 'Campus',
                'count': campus_data['count'] or 0,
                'avg_amount': campus_data['avg_amount'] or 0,
                'total_amount': campus_data['total_amount'] or 0,
                'std_dev': campus_data['std_dev'] or 0,
                'max_amount': campus_data['max_amount'] or 0,
                'min_amount': campus_data['min_amount'] or 0,
                'students_count': Student.objects.count()  # Tous les étudiants
            })
    
    # Export CSV si demandé
    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="comparaison_{comparison_type}_{now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        output = StringIO()
        writer = csv.writer(output)
        
        # En-têtes CSV
        headers = ['Nom', 'Type', 'Nombre dépenses', 'Montant moyen', 'Montant total', 
                  'Écart-type', 'Montant max', 'Montant min', 'Nombre étudiants']
        writer.writerow(headers)
        
        # Données
        for item in comparison_data:
            writer.writerow([
                item['name'], item['type'], item['count'], 
                f"{item['avg_amount']:.0f}", f"{item['total_amount']:.0f}",
                f"{item['std_dev']:.0f}", f"{item['max_amount']:.0f}", 
                f"{item['min_amount']:.0f}", item['students_count']
            ])
        
        response.write(output.getvalue())
        return response
    
    context = {
        'comparison_data': comparison_data,
        'neighborhoods': neighborhoods,
        'villes': villes,
        'campus_types': campus_types,
        'selected_neighborhoods': selected_neighborhoods,
        'selected_villes': selected_villes,
        'comparison_type': comparison_type,
        'total_comparisons': len(comparison_data)
    }
    
    return render(request, 'core/comparison.html', context)
