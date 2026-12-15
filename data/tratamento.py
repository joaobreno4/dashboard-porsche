"""
Tratamento da base Porsche antes de ir para a dashboard.

Entrada : porsche_base.xlsx (planilha do desafio, baixada do link da DIO; não vai para o repositório)
Saída   : porsche_tratada.csv  (só as colunas usadas, já em número)
          vendas.json          (o mesmo conteúdo, no formato embutido no index.html)

Uso: python tratamento.py porsche_base.xlsx
"""
import csv
import json
import sys
from datetime import date

import openpyxl

HOJE = date(2026, 12, 15)  # data de referência do tratamento

# Família = primeira palavra do modelo (911, 718, Cayenne, Macan, Panamera, Taycan)
def familia(modelo: str) -> str:
    return modelo.split()[0]

PAGAMENTO_PT = {
    "Wire Transfer": "Transferência (wire)",
    "Bank Transfer": "Transferência bancária",
    "ACH Payment": "ACH",
    "Credit Card": "Cartão de crédito",
    "Debit Card": "Cartão de débito",
    "Financing": "Financiamento",
    "Lease": "Leasing",
    "Cash": "Dinheiro",
    "Crypto Payment": "Cripto",
}

# 10 status sanitizados agrupados em 4 etapas de negócio
STATUS_GRUPO = {
    "Delivered": "Entregue",
    "In Transit": "A caminho",
    "Shipped": "A caminho",
    "Awaiting Delivery": "A caminho",
    "Awaiting Pickup": "A caminho",
    "Pending": "Aguardando aprovação",
    "Pending Approval": "Aguardando aprovação",
    "Pending Review": "Aguardando aprovação",
    "Awaiting Review": "Aguardando aprovação",
    "Cancelled": "Cancelada",
}


def main(caminho: str) -> None:
    ws = openpyxl.load_workbook(caminho, data_only=True).active
    linhas = list(ws.iter_rows(values_only=True))
    cab, dados = linhas[0], linhas[1:]
    col = {nome: i for i, nome in enumerate(cab)}

    saida = []
    for r in dados:
        modelo = r[col["PorscheModelSanitized"]].strip()
        data_venda = str(r[col["SaleDateSanitized"]])
        if data_venda == "INVALID":
            flag_data = "inválida"
            data_venda = ""
        elif date.fromisoformat(data_venda) > HOJE:
            flag_data = "futura"
        else:
            flag_data = "ok"
        status = r[col["DeliveryStatusSanitized"]]
        saida.append({
            "id": int(r[col["sale_id"]]),
            "modelo": modelo,
            "familia": familia(modelo),
            "ano": int(r[col["ModelYearSanitized"]]),
            "preco": round(float(r[col["SalesPriceSanitized"]]), 2),
            "km_milhas": int(float(r[col["VehicleMileageSanitized"]])),
            "pagamento": PAGAMENTO_PT[r[col["PayMethodSanitized"]]],
            "cidade": r[col["CitySanitized"]],
            "estado": r[col["StateSanitized"]],
            "status": STATUS_GRUPO[status],
            "status_original": status,
            "data_venda": data_venda,
            "flag_data": flag_data,
        })
    # customer_name e salesperson ficam de fora: são dados pessoais e
    # nenhuma pergunta de negócio da dashboard precisa deles.

    saida.sort(key=lambda v: v["id"])
    with open("porsche_tratada.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(saida[0].keys()))
        w.writeheader()
        w.writerows(saida)
    with open("vendas.json", "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, separators=(",", ":"))

    from collections import Counter
    print(len(saida), "vendas |", Counter(v["flag_data"] for v in saida))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "porsche_base.xlsx")
