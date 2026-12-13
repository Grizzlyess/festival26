import json
from pathlib import Path
import pandas as pd
import re


BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "raw" / "visitantes.csv"
OUTPUT_PATH = BASE_DIR / "web" / "public" / "visitantes.json"

df = pd.read_csv(CSV_PATH)


def contar_simples(serie):
    contagem = serie.dropna().astype(str).str.strip().value_counts()
    return [{"label": k, "value": int(v)} for k, v in contagem.items()]

def contar_ordenado(serie, ordem):
    contagem = serie.dropna().astype(str).str.strip().value_counts()
    return [{"label": item, "value": int(contagem.get(item, 0))} for item in ordem]


def contar_multipla(serie):
    itens = (
        serie.dropna()
        .astype(str)
        .apply(lambda x: re.split(r",\s*(?![^()]*\))", x))
        .explode()
        .str.strip()
    )
    itens = itens[itens != ""]
    contagem = itens.value_counts()
    return [{"label": k, "value": int(v)} for k, v in contagem.items()]



hospedados_df = df[df["hospedado"].astype(str).str.strip().str.lower() == "sim"].copy()

hospedados_df["nomeHotel"] = hospedados_df["nomeHotel"].replace(
    to_replace=r"(?i)^teste$", value=pd.NA, regex=True
)

cidades = df["cidade"].dropna().astype(str).str.strip()
top_cidades = cidades.value_counts().head(15)

sugestoes_validas = (
    df["sugestoes"]
    .dropna()
    .astype(str)
    .str.strip()
)
sugestoes_validas = sugestoes_validas[
    ~sugestoes_validas.isin(["", ".", "-", "...", "n/a", "N/A", "não", "Não", "nada", "Nada"])
    & (sugestoes_validas.str.len() > 3)
]

# Corrigindo algumas células repetidas por formatação 
gasto_limpo = df["gastoPorDia"].replace({
    "De R$ 51,00 a R$ 100,01": "De R$ 51,00 a R$ 100,00",
    "De R$ 51,00 a R$ 100,02": "De R$ 51,00 a R$ 100,00",
})

ordem_gasto = [
    "Até R$ 50,00",
    "De R$ 51,00 a R$ 100,00",
    "De R$ 101,00 a R$ 200,00",
    "De R$ 201,00 a R$ 500,00",
    "Mais de R$ 500,00",
]

dados = {
    "resumo": {
        "totalVisitantes": int(len(df)),
        "percentualRecomendaria": round((df["recomendaria"] == "Sim, com certeza").mean() * 100, 1),
        "percentualRetornaria": round((df["pretendeRetornar"] == "Sim, com certeza").mean() * 100, 1),
        "totalHospedados": int(len(hospedados_df)),
        "percentualHospedados": round((len(hospedados_df) / len(df)) * 100, 1),
    },
    "perfil": {
        "genero": contar_simples(df["genero"]),
        "estadoCivil": contar_simples(df["estadoCivil"]),
        "faixaEtaria": contar_simples(df["faixaEtaria"]),
        "escolaridade": contar_simples(df["escolaridade"]),
        "renda": contar_simples(df["renda"]),
        "topCidades": [{"label": k, "value": int(v)} for k, v in top_cidades.items()],
    },
    "turismo": {
        "tipoHospedagem": contar_simples(hospedados_df["tipoHospedagem"]),
        "localHospedagem": contar_simples(hospedados_df["localHospedagem"]),
        "mediaPessoasHospedadas": round(
            pd.to_numeric(hospedados_df["qtdPessoasHospedadas"], errors="coerce").mean(), 1
        ),
    },
    "experiencia": {
        "diasVisita": contar_simples(df["diasVisita"]),
        "gastoPorDia": contar_simples(df["gastoPorDia"]),
        "comoConheceu": contar_multipla(df["comoConheceu"]),
        "aspectosGostou": contar_multipla(df["aspectosGostou"]),
        "pretendeRetornar": contar_simples(df["pretendeRetornar"]),
        "recomendaria": contar_simples(df["recomendaria"]),
        "iniciativaGarrafas": contar_simples(df["iniciativaGarrafas"]),
    },
    "sugestoes": {
        "totalValidas": int(len(sugestoes_validas)),
        "amostra": sugestoes_validas.head(30).tolist(),
    },
}

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(dados, f, ensure_ascii=False, indent=2)

print(f"Arquivo gerado com sucesso em: {OUTPUT_PATH}")