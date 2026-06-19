from django.db import models

class Incidente(models.Model):
    # DADOS DA OCORRÊNCIA
    data = models.DateField(verbose_name="Data do Incidente")
    municipio = models.CharField(max_length=100, verbose_name="Município (Ex: Recife, Olinda)")
    praia = models.CharField(max_length=150, verbose_name="Local/Praia")
    
    # DADOS DA VÍTIMA E ESPÉCIE
    vitima = models.CharField(max_length=150, verbose_name="Vítima (Perfil/Atividade)", blank=True, null=True)
    especie = models.CharField(max_length=100, verbose_name="Espécie (Ex: Cabeça-chata, Tigre)", blank=True, null=True)
    
    # GRAVIDADE
    fatal = models.BooleanField(default=False, verbose_name="Incidente Fatal?")
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    
    # OBSERVAÇÕES
    descricao = models.TextField(verbose_name="Descrição Adicional", blank=True, null=True)

    # Como o incidente vai aparecer escrito lá no Painel Admin
    def __str__(self):
        return f"{self.data.strftime('%d/%m/%Y')} - {self.praia} ({self.municipio})"

    class Meta:
        verbose_name = "Incidente"
        verbose_name_plural = "Incidentes"
        ordering = ['-data'] # Ordena do mais recente para o mais antigo