import requests
import json

from datetime import datetime
from pathlib import Path

from config import (
    LOCALIDADE,
    LATITUDE,
    LONGITUDE,
    DATA_INICIO,
    DATA_FIM,
    FUSO_HORARIO,
    VARIAVEIS,
    URL_API,
    PASTA_ORIGINAIS,
    validar_configuracoes
)


def coletar_dados():

    # 1. Validar configurações
    validar_configuracoes()

    # 2. Preparar parâmetros da API
    parametros = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": DATA_INICIO,
        "end_date": DATA_FIM,
        "daily": ",".join(VARIAVEIS),
        "timezone": FUSO_HORARIO,
        "temperature_unit": "celsius",
        "precipitation_unit": "mm"
    }

    print("Iniciando coleta de dados...")
    print(f"Localidade: {LOCALIDADE}")
    print(f"Período: {DATA_INICIO} até {DATA_FIM}")

    # 3. Realizar requisição HTTP
    try:

        resposta = requests.get(
            URL_API,
            params=parametros,
            timeout=30
        )

        resposta.raise_for_status()

        dados = resposta.json()

    except requests.exceptions.RequestException as erro:

        raise RuntimeError(
            f"Erro na comunicação com a API: {erro}"
        ) from erro

    except ValueError as erro:

        raise RuntimeError(
            "A resposta recebida não contém um JSON válido."
        ) from erro

    # 4. Preservar resposta original
    PASTA_ORIGINAIS.mkdir(
        parents=True,
        exist_ok=True
    )

    horario_coleta = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    caminho = (
        PASTA_ORIGINAIS /
        f"open_meteo_{horario_coleta}.json"
    )

    with open(caminho, "w", encoding="utf-8") as arquivo:

        json.dump(
            dados,
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    print(f"\nJSON original salvo em: {caminho}")

    # 5. Verificar resposta da API
    if dados.get("error"):

        raise RuntimeError(
            f"Erro informado pela API: {dados.get('reason')}"
        )

    if "daily" not in dados:

        raise ValueError(
            "A resposta não contém os dados diários esperados."
        )

    diario = dados["daily"]

    campos_obrigatorios = ["time"] + VARIAVEIS

    for campo in campos_obrigatorios:

        if campo not in diario:

            raise ValueError(
                f"Campo ausente na resposta: {campo}"
            )

    # 6. Conferir quantidade de registros
    quantidade = len(diario["time"])

    for campo in VARIAVEIS:

        if len(diario[campo]) != quantidade:

            raise ValueError(
                f"Quantidade inconsistente no campo {campo}."
            )

    if quantidade != 30:

        raise ValueError(
            f"Esperados 30 registros, recebidos {quantidade}."
        )

    # 7. Conferir datas
    datas = diario["time"]

    from datetime import date, timedelta

    datas_esperadas = [
        (date.fromisoformat(DATA_INICIO) +
         timedelta(days=i)).isoformat()
        for i in range(30)
    ]

    if datas != datas_esperadas:

        raise ValueError(
            "As datas recebidas não correspondem ao período esperado."
        )

    # 8. Resumo da coleta
    print("\nColeta concluída com sucesso!")
    print(f"Registros recebidos: {quantidade}")
    print(f"Variáveis: {', '.join(VARIAVEIS)}")
    print(f"Arquivo: {caminho}")

    return dados


if __name__ == "__main__":

    dados = coletar_dados()
