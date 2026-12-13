from pathlib import Path


# CONFIGURAÇÕES GERAIS


LOCALIDADE = "Porto Alegre, RS"

# Coordenadas geográficas
LATITUDE = -30.03
LONGITUDE = -51.23

# Período de análise

DATA_INICIO = "2026-10-01"
DATA_FIM = "2026-10-30"

# Fuso horário
FUSO_HORARIO = "America/Sao_Paulo"

# Variáveis meteorológicas
VARIAVEIS = [
    "temperature_2m_min",
    "temperature_2m_max",
    "precipitation_sum"
]


# CAMINHOS DO PROJETO


BASE_DIR = Path(__file__).resolve().parent

PASTA_DADOS = BASE_DIR / "dados"
PASTA_ORIGINAIS = PASTA_DADOS / "originais"
PASTA_PROCESSADOS = PASTA_DADOS / "processados"

BANCO_DADOS = PASTA_DADOS / "observatorio.duckdb"

# Endpoint da API
URL_API = "https://archive-api.open-meteo.com/v1/archive"



# VALIDAÇÃO DAS CONFIGURAÇÕES


def validar_configuracoes():

    if LOCALIDADE == "A DEFINIR":
        raise ValueError("Defina a localidade do projeto.")

    if LATITUDE is None or LONGITUDE is None:
        raise ValueError("Defina as coordenadas geográficas.")

    if not (-90 <= LATITUDE <= 90):
        raise ValueError("Latitude inválida.")

    if not (-180 <= LONGITUDE <= 180):
        raise ValueError("Longitude inválida.")

    from datetime import date

    inicio = date.fromisoformat(DATA_INICIO)
    fim = date.fromisoformat(DATA_FIM)

    if (fim - inicio).days + 1 != 30:
        raise ValueError(
            "O período deve conter exatamente 30 dias."
        )

    if fim < inicio:
        raise ValueError("A data final deve ser posterior à inicial.")

    return True