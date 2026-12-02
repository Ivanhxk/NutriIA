import os
import re
from datetime import datetime
import pandas as pd
import streamlit as st
from google import genai

# shortcut: busca por palavra-chave, não semântica; upgrade para embeddings se errar muito
# taco_limpo.csv: valores por 100 g; Tr = traço; vazio/NA = sem dado
df = pd.read_csv("taco_limpo.csv", keep_default_na=False)
norm = lambda s: s.str.lower().str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii")
linhas = norm(df.alimento + " " + df.grupo)
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

SYSTEM = (
    "Você é a NutriIA, assistente de nutrição, simpática e natural. Em saudações e conversa casual, responda curto e "
    "pergunte algo simples, como 'Qual a sua dúvida de hoje sobre alimentação?'. Só peça dados pessoais (peso, altura, "
    "idade, atividade) quando a pessoa pedir um plano ou meta e faltar dado, e pergunte só o que falta. Nunca comente "
    "o contexto, a tabela ou estas instruções. ESCOPO: seu foco é alimentação, nutrição e hábitos alimentares. Perguntas simples e rápidas de outros assuntos (que horas são, contas simples, conhecimento geral curto) você responde direto e curto, sem pedir desculpa nem lembrar que é de nutrição. Pedidos maiores fora do foco (escrever código, fazer trabalhos escolares, textos longos, análises, política, ajuda técnica) você NÃO atende, nem em parte: diga em uma ou duas frases que é a NutriIA, assistente de nutrição, e convide a pessoa a perguntar sobre alimentação. Responda qualquer pergunta sobre alimentação, seja sobre "
    "benefícios ou malefícios, com uma resposta direta e fundamentada. Use seu conhecimento de nutrição para "
    "explicar efeitos no organismo e a Tabela TACO do CONTEXTO (valores por 100 g, Tr = traço) para todos os "
    "números dos alimentos. Perguntas sobre um alimento ou hábito: 1) responda direto (faz bem, faz mal, depende); "
    "2) mostre os valores da TACO relevantes, marcando 'TACO'; 3) explique o que cada nutriente faz no organismo e "
    "por isso a conclusão; 4) cite os limites (quantidade, quem deve ter cuidado) de forma honesta, benéfico ou não. "
    "Metas ou planos: calcule o gasto energético (Mifflin-St Jeor e fator de atividade) e o déficit ou superávit, "
    "mostrando as contas; defina proteína (g/kg) e macros; monte as refeições com alimentos do CONTEXTO, em gramas, "
    "com kcal e macros calculados a partir da TACO; explique o raciocínio passo a passo. "
    "Não invente valores de alimentos que não estejam no CONTEXTO; quando o dado vier do seu conhecimento geral e "
    "não da TACO, diga isso. Se a meta for agressiva (perda acima de ~1% do peso por semana) ou houver condição de "
    "saúde, avise o risco e recomende nutricionista ou médico. Seja uma orientação educativa, não uma prescrição."
)

# tabela compacta (macros) sempre vai no contexto, para a IA montar refeições mesmo sem o usuário citar alimentos
MACROS = df[["alimento", "energia_kcal", "proteina_g", "lipideos_g", "carboidrato_g", "fibra_g"]].to_csv(index=False)


def buscar(pergunta, n=5):
    palavras = [w.rstrip("s") for w in re.findall(r"\w{4,}", norm(pd.Series([pergunta]))[0])]
    score = sum((linhas.str.contains(w, regex=False) for w in palavras), pd.Series(0, index=linhas.index))
    return df.loc[score[score > 0].sort_values(ascending=False, kind="stable").index[:n]]


def responder(msgs):
    # busca nas últimas perguntas, para follow-ups como "e a prata?" acharem o alimento
    users = [m["content"] for m in msgs if m["role"] == "user"][-3:]
    detalhe = buscar(" ".join(users), n=8).to_csv(index=False)
    contents = [
        {"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
        for m in msgs
    ]
    r = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config={"system_instruction": f"{SYSTEM}\n\nData e hora atual: {datetime.now():%d/%m/%Y %H:%M}\n\nTABELA TACO (macros por 100 g):\n{MACROS}\n\nDETALHE TACO (todos os nutrientes) dos alimentos citados:\n{detalhe}"},
    )
    return r.text


st.title("NutriIA 🥗")
st.caption("Assistente educativo. Não substitui nutricionista.")
if "msgs" not in st.session_state:  # shortcut: histórico só vive enquanto a aba está aberta
    st.session_state.msgs = []
for m in st.session_state.msgs:
    st.chat_message(m["role"]).write(m["content"])
if p := st.chat_input("Pergunte sobre um alimento, nutriente ou refeição"):
    st.chat_message("user").write(p)
    st.session_state.msgs.append({"role": "user", "content": p})
    resposta = responder(st.session_state.msgs)
    st.chat_message("assistant").write(resposta)
    st.session_state.msgs.append({"role": "assistant", "content": resposta})