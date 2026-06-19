from django.shortcuts import render
from .models import Incidente
from django.db.models import Count
from django.db.models.functions import ExtractYear
import json

def home(request):
    # Contagem para os cards da página inicial
    total_incidentes = Incidente.objects.count()
    total_fatais = Incidente.objects.filter(fatal=True).count()

    context = {
        'total_incidentes': total_incidentes,
        'total_fatais': total_fatais,
    }
    return render(request, 'portal/home.html', context)

def especies(request):
    return render(request, 'portal/especies.html')

def mapa(request):
    # Procura apenas incidentes que tenham latitude e longitude preenchidas
    incidentes_com_gps = Incidente.objects.exclude(latitude__isnull=True).exclude(longitude__isnull=True)
    
    context = {
        'incidentes': incidentes_com_gps,
    }
    return render(request, 'portal/mapa.html', context)

def dados(request):
    # 1. Pega todos os incidentes para a tabela (ordenados do mais recente)
    todos_incidentes = Incidente.objects.all().order_by('-data')

    # 2. LÓGICA DO GRÁFICO DE MUNICÍPIOS
    # Agrupa por município e conta quantos IDs existem em cada um
    municipios_qs = Incidente.objects.values('municipio').annotate(total=Count('id')).order_by('-total')
    labels_municipios = [item['municipio'] for item in municipios_qs]
    valores_municipios = [item['total'] for item in municipios_qs]

    # 3. LÓGICA DO GRÁFICO DE EVOLUÇÃO TEMPORAL
    # Extrai o ano da data e agrupa por ele
    anos_qs = Incidente.objects.annotate(year=ExtractYear('data')).values('year').annotate(total=Count('id')).order_by('year')
    labels_anos = [str(item['year']) for item in anos_qs]
    valores_anos = [item['total'] for item in anos_qs]

    # 4. Empacota tudo para enviar ao HTML
    # O json.dumps transforma a lista do Python em algo que o JavaScript entende
    context = {
        'incidentes': todos_incidentes,
        'labels_municipios': json.dumps(labels_municipios),
        'valores_municipios': json.dumps(valores_municipios),
        'labels_anos': json.dumps(labels_anos),
        'valores_anos': json.dumps(valores_anos),
    }
    
    return render(request, 'portal/dados.html', context)