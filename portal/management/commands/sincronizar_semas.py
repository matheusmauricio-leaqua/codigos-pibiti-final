from django.core.management.base import BaseCommand
import pandas as pd
from datetime import date
from portal.models import Incidente

class Command(BaseCommand):
    help = 'Robô com GPS Turbinado: Mapeia nomes específicos da SEMAS para coordenadas reais.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('Iniciando sincronização final com GPS de Alta Precisão...'))

        # DICIONÁRIO OFICIAL (Coordenadas ultraprecisas na água)
        COORDENADAS_PRAIAS = {
            # JABOATÃO
            'IGREJA DE PIEDADE': (-8.169680352352033, -34.913203699975774),
            'GOLDEN BEACH': (-8.179918731017308, -34.91587445115493),
            'HOTEL BRITÔNIE': (-8.16301061799546, -34.90979538543362),
            'PRÓXIMO AO HOSPITAL DA AERONÁUTICA': (-8.157036554011876, -34.907815448679536),
            'BARRA DE JANGADA': (-8.221010871297532, -34.92050919360959),
            'CANDEIAS': (-8.193323269317396, -34.915516296225405),
            'NÃO IDENTIFICADO': (-8.18358771338999, -34.91655872065916),
            'BAR PICANHA DO TIO DADÁ': (-8.184933127452602, -34.91621690833595),
            'RESTAURANTE COSTA DO SOL': (-8.221988047714156, -34.922038023042155),
            'Nº 2802': (-8.116003652663816, -34.889141866095706),
            'DANGER': (-8.197547932387666, -34.915181637431566),
            
            # RECIFE
            'ACAIACA': (-8.11907383115189, -34.891773873317184),
            'CASTELINHO': (-8.129516302413561, -34.89591915783881),
            'POSTO 6': (-8.118456094013792, -34.8911789616752),
            '1º JARDIM': (-8.102385061738849, -34.88247792777653),
            '2º JARDIM': (-8.105634889774693, -34.883753320358096),
            'BRASÍLIA TEIMOSA': (-8.086067489244805, -34.87449732855939),
            'ED. VILAS BOAS': (-8.114652637361926, -34.88308107235178),
            'HOTEL GRAND MERCURE': (-8.12576617914542, -34.89340065771295),
            'EDF. PORTUGAL': (-8.121818310478107, -34.891771184100584),
            'EM FRENTE AO EDF. ANABELLA, Nº4772': (-8.131382744031683, -34.89669593755963),
            'PRÓX. O EDIFÍCIO EL GRECO Nº6500': (-8.133525076703743, -34.897910782822876),
            'BOA VIAGEM': (-8.125729087364554, -34.89425501427727),
            'PINA': (-8.098461552007059, -34.87889199436043),
            'BARRACA DE COCO Nº 29': (-8.126348165308048, -34.89248659169501),

            # LITORAL NORTE
            'PRAIA DE DEL CHIFRE': (-8.024832600733582, -34.85281958123153),
            'PAU AMARELO': (-7.922801045859067, -34.8146004973822),
            'IGARASSU': (-7.832095465980418, -34.837680658265946),
            'ITAMARACÁ': (-7.812415923993886, -34.83647357395128),
            'GOIANA': (-7.656032294916784, -34.810670987712996),
            'PONTAS DE PEDRA': (-7.628836940104713, -34.80732407480214),
            
            # LITORAL SUL
            'PRAIA DE ENSEADA DOS CORAIS': (-8.327328591737094, -34.947171392469926),
            'PAIVA': (-8.260279874981919, -34.94206479166851),
            
            # FERNANDO DE NORONHA
            'BAÍA DE SUESTE': (-3.866302962043872, -32.423698965479666),
            'PRAIA DO LEÃO': (-3.871570986210061, -32.437126780729386),
            'PRAIA DA ANPESCA': (-3.8710135368508745, -32.43518347645218),
            'PRAIA DA CACIMBA': (-3.847956173103723, -32.43767305907563),
            'PRAIA DO BODE': (-3.846676599750175, -32.43499348071717),
            'PRAIA DE CONCEIÇÃO': (-3.8401629466991305, -32.41858945399206),
            'CACIMBA DO PADRE': (-3.847880797393611, -32.44009053206676),
            'LEÃO': (-3.8716467524068707, -32.44023127021693),
            'CONCEIÇÃO': (-3.8403966664064106, -32.417455200152496),
            'BODE': (-3.847562818597086, -32.43791938315972)
        }

        meses = {'JAN': 1, 'FEV': 2, 'MAR': 3, 'ABR': 4, 'MAI': 5, 'JUN': 6,
                 'JUL': 7, 'AGO': 8, 'SET': 9, 'OUT': 10, 'NOV': 11, 'DEZ': 12}

        arquivos = ['planilha_semas.xlsx', 'planilha_noronha.xlsx']
        
        for arquivo in arquivos:
            try:
                df = pd.read_excel(arquivo, skiprows=4, header=None)
                for index, row in df.iterrows():
                    if pd.isna(row[0]): break
                    
                    data_incidente = date(int(row[6]), meses.get(str(row[5]).strip().upper(), 1), int(row[4]))
                    municipio_nome = str(row[1]).strip().upper()
                    praia_nome = str(row[3]).strip().upper()
                    
                    lat, lng = COORDENADAS_PRAIAS.get(praia_nome, (None, None))

                    # === O PULO DO GATO: CORREÇÃO DE PRAIAS GENÉRICAS ===
                    if praia_nome == 'NÃO IDENTIFICADO':
                        if 'GOIANA' in municipio_nome:
                            lat, lng = (-7.656032, -34.810670) # Joga para o mar de Goiana
                        elif 'PAULISTA' in municipio_nome:
                            lat, lng = (-7.922801, -34.814600) # Joga para o mar de Paulista
                        elif 'RECIFE' in municipio_nome:
                            lat, lng = (-8.125729, -34.894255) # Joga para o mar de Recife
                        # Se for Jaboatão, ele já pegou a coordenada certa no dicionário original

                    if lat is None:
                        self.stdout.write(self.style.WARNING(f"⚠️ ALERTA DE MAPA: Praia '{praia_nome}' não encontrada no dicionário! Sem GPS."))

                    Incidente.objects.update_or_create(
                        data=data_incidente,
                        municipio=str(row[1]).strip(),
                        praia=str(row[3]).strip(),
                        defaults={
                            'vitima': str(row[8]).strip(),
                            'fatal': True if 'morto' in str(row[7]).lower() else False,
                            'descricao': f"Lesão: {str(row[16]).strip()}",
                            'latitude': lat,
                            'longitude': lng
                        }
                    )
                self.stdout.write(self.style.SUCCESS(f'Processado com sucesso: {arquivo}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Erro ao processar {arquivo}: {e}'))

        self.stdout.write(self.style.SUCCESS('Sincronização Finalizada! Cheque os avisos amarelos acima para corrigir o mapa. 🚀'))