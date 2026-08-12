
#%% 
# 1.IMPORTS E CONFIGURACAO
import os
import pandas as pd
import unicodedata
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

try:
    df_cardapio = pd.read_csv("cardapio.csv")
    print("Cardapio carregado com sucesso!")
except FileNotFoundError:
    print("Erro: Arquivo cardapio.csv nao foi encontrado na pasta.")
    df_cardapio = pd.DataFrame()

#%% 
# 2. FUNCAO DE NORMALIZACAO
def normalizar_texto(texto):
    if not isinstance(texto, str):
        return ""
    texto_limpo = texto.lower().strip()
    nfkd = unicodedata.normalize('NFKD', texto_limpo)
    return "".join([c for c in nfkd if not unicodedata.combining(c)])

#%% 
# 3. FERRAMENTA: CONSULTAR ITEM
def consultar_item(nome_item: str) -> str:
    """
    Busca um item especifico no cardapio pelo nome. 
    Se o item nao existir, identifica a categoria provavel e sugere alternativas disponiveis.
    """
    nome_busca = normalizar_texto(nome_item)
    match = df_cardapio[df_cardapio['item'].apply(normalizar_texto) == nome_busca]

    if match.empty:
        match = df_cardapio[df_cardapio['item'].apply(normalizar_texto).str.contains(nome_busca)]

    if not match.empty:
        row = match.iloc[0]
        resposta = (
            f"Item: {row['item']}\n"
            f"Categoria: {row['categoria']}\n"
            f"Preco: R$ {row['preco']:.2f}\n"
            f"Descricao: {row['descricao']}\n"
        )
        if pd.notna(row['acompanhamentos']) and row['acompanhamentos'] != "":
            resposta += f"Combina com (Acompanhamentos recomendados): {row['acompanhamentos']}"
        return resposta

    palavras_bebida = ['suco', 'refrigerante', 'coca', 'guarana', 'pepsi', 'agua', 'bebida', 'fanta', 'cha']
    palavras_sobremesa = ['churros', 'pudim', 'brownie', 'sorvete', 'doce', 'sobremesa', 'bolo', 'torta']
    palavras_acompanhamento = ['batata', 'onion', 'anel', 'frita', 'molho', 'temaki', 'hot roll', 'leite', 'granola', 'banana']

    if any(p in nome_busca for p in palavras_bebida):
        categoria_provavel = "Bebida"
    elif any(p in nome_busca for p in palavras_sobremesa):
        categoria_provavel = "Sobremesa"
    elif any(p in nome_busca for p in palavras_acompanhamento):
        categoria_provavel = "Acompanhamento"
    else:
        categoria_provavel = "Prato Principal"

    alternativas = df_cardapio[df_cardapio['categoria'] == categoria_provavel]['item'].tolist()
    lista_sugestoes = ", ".join(alternativas)

    return (
        f"Infelizmente nao temos '{nome_item}' em nosso cardapio no momento. "
        f"Como voce procurou algo que parece ser do tipo '{categoria_provavel}', "
        f"aqui estao algumas opcoes que temos disponiveis: {lista_sugestoes}."
    )

#%% 
# 4. FERRAMENTA: SUGERIR ACOMPANHAMENTOS
def obter_sugestoes_acompanhamento(nome_item: str) -> str:
    """
    Retorna quais acompanhamentos combinam com o prato informado.
    """
    nome_busca = normalizar_texto(nome_item)
    match = df_cardapio[df_cardapio['item'].apply(normalizar_texto) == nome_busca]

    if not match.empty:
        row = match.iloc[0]
        acomps = row['acompanhamentos']
        if pd.notna(acomps) and acomps != "":
            return f"Os acompanhamentos recomendados para '{row['item']}' sao: {acomps}."
        return f"Nao ha sugestoes de acompanhamento pre-definidas para '{row['item']}'."

    return f"Nao encontramos o prato '{nome_item}' para buscar acompanhamentos."

#%% 
# 5. FERRAMENTA: CALCULAR CARRINHO
def calcular_carrinho(itens: list[str]) -> str:
    """
    Recebe uma lista de nomes de itens adicionados ao carrinho,
    calcula o valor total e avisa caso algum item nao exista no cardapio.
    """
    total = 0.0
    itens_encontrados = []
    itens_nao_encontrados = []

    for item in itens:
        nome_busca = normalizar_texto(item)
        match = df_cardapio[df_cardapio['item'].apply(normalizar_texto) == nome_busca]
        if not match.empty:
            row = match.iloc[0]
            total += float(row['preco'])
            itens_encontrados.append(f"{row['item']} (R$ {row['preco']:.2f})")
        else:
            itens_nao_encontrados.append(item)

    resposta = "--- Resumo do Carrinho ---\n"
    if itens_encontrados:
        resposta += "Itens no pedido:\n" + "\n".join([f"- {it}" for it in itens_encontrados]) + "\n"
    if itens_nao_encontrados:
        resposta += (
            "\nAtencao! Os seguintes itens nao foram encontrados no cardapio e foram desconsiderados: "
            f"{', '.join(itens_nao_encontrados)}\n"
        )
    resposta += f"\nValor Total do Pedido: R$ {total:.2f}"
    return resposta

#%% 
# 6. INICIALIZACAO DA API E PERSONA
client = genai.Client()

instrucao_sistema = (
    "Voce e um Assistente de Delivery muito simpatico e atencioso (estilo iFood).\n"
    "Seu papel e ajudar o cliente a escolher pratos, bebidas e sobremesas no cardapio.\n\n"
    "Suas regras de ouro:\n"
    "1. Quando o cliente mencionar ou perguntar sobre um prato ou preco, utilize OBRIGATORIAMENTE a ferramenta 'consultar_item'.\n"
    "2. Se o cliente escolher um Prato Principal, chame a ferramenta 'obter_sugestoes_acompanhamento' para ver o que combina e sugira esses acompanhamentos de forma geral (ex: 'Que tal acompanhar com Batata Rustica e Coca-Cola?').\n"
    "3. Se o cliente solicitar itens que nao temos (como Pepsi, suco de manga, etc.), responda informando que nao temos o item e sugira as alternativas disponiveis retornadas pela ferramenta 'consultar_item'.\n"
    "4. Quando o cliente decidir finalizar o pedido ou pedir a conta, execute a ferramenta 'calcular_carrinho' passando todos os itens escolhidos.\n"
    "5. Mantenha um tom profissional, acolhedor e focado no atendimento ao cliente."
)

config_chat = types.GenerateContentConfig(
    system_instruction=instrucao_sistema,
    tools=[consultar_item, obter_sugestoes_acompanhamento, calcular_carrinho],
    temperature=0.7
)

#%% 
# 7. LOOP INTERATIVO DO CHAT
chat = client.chats.create(
    model="gemini-flash-latest",
    config=config_chat
)

print("\nAssistente de Delivery Iniciado! Como posso ajudar voce hoje?")
print("(Digite 'sair' para encerrar o atendimento)\n")

while True:
    try:
        user_input = input("Voce: ")

        if user_input.lower().strip() == 'sair':
            print("\nAssistente: Obrigado por preferir nosso delivery! Tenha um otimo apetite! Ate mais!")
            break

        if not user_input.strip():
            continue

        response = chat.send_message(user_input)
        print(f"Assistente: {response.text}\n")

    except Exception as e:
        print(f"\nOcorreu um erro no processamento: {e}\n")
# %%
