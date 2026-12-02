# NutriIA 🥗

Assistente de nutrição em chatbot web, com caráter educativo. Projeto final de Programação Avançada - Inteligência Artificial (TECINFO-UFRN / PROGIA), por Carol Jones e Ivan Vinícius.

## O que faz

- Responde dúvidas sobre alimentação (benefícios, cuidados, comparações, metas) em uma conversa com histórico.
- Usa a **Tabela TACO** (composição de 597 alimentos, valores por 100 g) para os números e um **modelo fundacional (Gemini)** para interpretar a pergunta e explicar o raciocínio.
- Não faz diagnóstico, não substitui nutricionista e avisa quando uma meta é arriscada.

## Pipeline

1. `TACO.xlsx` → limpeza (cabeçalho, categorias, vírgula decimal) → `taco_limpo.csv`.
2. Pergunta do usuário → busca por palavras nos nomes dos alimentos (sem acento, singular/plural).
3. Contexto enviado ao Gemini: tabela de macros completa + detalhe de todos os nutrientes dos alimentos encontrados + histórico da conversa.
4. Resposta com os valores da TACO e a explicação do modelo.

## Como rodar

```
pip install -r requirements.txt
set GEMINI_API_KEY=sua_chave      # Mac/Linux: export GEMINI_API_KEY=sua_chave
python -m streamlit run app.py
```

Chave gratuita em https://aistudio.google.com. Nunca coloque a chave no código.

## Arquivos

- `app.py`: app Streamlit (busca na TACO + chamada ao Gemini).
- `taco_limpo.csv`: TACO já limpa.
- `requirements.txt`: dependências.

## Limites

- Só a TACO está integrada. Guia Alimentar e materiais da ANVISA são próximos passos.
- A busca é por palavra-chave, não semântica.
- A interpretação dos efeitos no organismo vem do conhecimento do modelo, não da TACO.
- O histórico da conversa existe só enquanto a aba está aberta.
