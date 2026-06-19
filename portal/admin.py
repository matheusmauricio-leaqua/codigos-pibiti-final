from django.contrib import admin
from .models import Incidente

@admin.register(Incidente)
class IncidenteAdmin(admin.ModelAdmin):
    # Colunas que vão aparecer na lista do painel
    list_display = ('data', 'praia', 'municipio', 'especie', 'fatal')
    
    # Filtros na lateral direita
    list_filter = ('municipio', 'fatal', 'especie')
    
    # Campo de busca lá no topo
    search_fields = ('praia', 'municipio', 'vitima')
    
    # Ordenação padrão
    date_hierarchy = 'data'