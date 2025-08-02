import json
from datetime import datetime
from typing import List, Dict

import pandas as pd
import requests
from bs4 import BeautifulSoup


def _parse_brazilian_number(value: str) -> float:
    if value is None:
        return None
    cleaned = f"{value:,.6f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")
    try:
        return cleaned
    except (ValueError, TypeError):
        return None


def _fetch_html_for_ticker(ticker: str) -> str:
    url = f"https://statusinvest.com.br/acoes/{ticker.lower()}"
    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) '
            'Gecko/20100101 Firefox/117.0'
        ),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,'
                  'image/avif,image/webp,*/*;q=0.8',
        'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
        'Connection': 'keep-alive',
    }
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    return response.text


def _extract_earnings_json(html: str) -> List[Dict[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    input_tag = soup.find("input", {"id": "results"})
    if input_tag is None:
        raise ValueError(
            "Não foi possível localizar o campo de proventos no HTML."
        )
    json_value = input_tag.get("value", "")
    if not json_value:
        return []
    try:
        earnings = json.loads(json_value)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "O campo de proventos não contém um JSON válido."
        ) from exc
    if not isinstance(earnings, list):
        raise ValueError(
            "Formato inesperado de proventos: esperado uma lista de eventos."
        )
    return earnings


def obter_proventos(ticker: str, ano: int) -> pd.DataFrame:
    html = _fetch_html_for_ticker(ticker)
    earnings = _extract_earnings_json(html)
    registros = []

    for earning in earnings:
        try:
            tipo = earning.get('et')
            valor_str = earning.get('v') or earning.get('ov')
            valor = _parse_brazilian_number(valor_str)
            data_pagamento_br = earning['pd']
            data_pagamento = datetime.strptime(
                earning['pd'], '%d/%m/%Y').date()
            data_com = datetime.strptime(earning['ed'], '%d/%m/%Y').date()
        except (KeyError, ValueError):
            continue
        if data_pagamento.year == ano:
            registros.append({
                'Tipo': tipo,
                'DataCom': data_com,
                'DataPagamentoBr': data_pagamento_br,
                'ValorPorAcao': valor,
                'DataPagamento': data_pagamento,
            })
    df = pd.DataFrame(registros)
    if not df.empty:
        df = df.sort_values(by='DataPagamento',
                            ascending=False).reset_index(drop=True)
    return df


def main() -> None:
    try:
        ticker = input(
            'Informe o ticker da ação (por exemplo, BBAS3): '
        ).strip().upper()
        ano_str = input('Informe o ano desejado (ex.: 2025): ').strip()
        ano = int(ano_str)
    except (ValueError, EOFError):
        print('Entrada inválida. Encerrando.')
        return
    try:
        df = obter_proventos(ticker, ano)
    except Exception as exc:
        print(f'Erro ao obter proventos: {exc}')
        return
    if df.empty:
        print(
            f'Não foram encontrados proventos para {ticker} no ano de {ano}.')
    else:
        print(df.to_string(index=False))


if __name__ == '__main__':
    main()
