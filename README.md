🍔 Assistente de Delivery com IA (Agente Inteligente)

Agente de IA conversacional que atua como assistente de delivery, capaz de consultar cardápio, sugerir acompanhamentos e calcular o valor do pedido em tempo real, usando Function Calling para tomar decisões com base em dados reais, sem alucinar informações.

Projeto desenvolvido durante o bootcamp AWS. Agentes de IA em Campo (DIO + AWS).

💡 O diferencial deste projeto

A proposta original do bootcamp usa o Amazon Bedrock como motor de IA. Durante o desenvolvimento, minha conta AWS foi suspensa na etapa de verificação, em vez de esperar a resolução do suporte, pesquisei uma alternativa viável e reconstruí a arquitetura do zero usando a API do Google Gemini, mantendo a mesma lógica de agente com ferramentas (Function Calling).

Isso significou:

Entender a fundo o conceito de tool calling para adaptá-lo a um SDK diferente do proposto no curso
Resolver, sozinha, um problema real de infraestrutura antes mesmo de escrever a primeira linha do agente
Validar e corrigir inconsistências nos dados (itens sugeridos como acompanhamento que não existiam no cardápio)
Propor e implementar uma funcionalidade própria, não prevista no escopo original: quando o cliente pede um item que não existe, o agente identifica a categoria provável e sugere alternativas reais do cardápio, em vez de simplesmente dizer "não temos"
🧠 Como funciona

O agente recebe o pedido do cliente em linguagem natural e decide, de forma autônoma, quais ferramentas chamar para responder:

Ferramenta	O que faz
consultar_item:	Busca um prato pelo nome; se não existir, identifica a categoria (bebida, sobremesa, etc.) e sugere alternativas disponíveis
obter_sugestoes_acompanhamento:	Retorna os acompanhamentos que combinam com o prato escolhido
calcular_carrinho:	Soma o valor total dos itens escolhidos e avisa se algum item não foi reconhecido

A busca de itens é resiliente a erros de digitação e acentuação (ex: "hamburguer" ou "hambúrguer" retornam o mesmo resultado), graças a uma função de normalização de texto.

🛠️ Tecnologias
Python
Google Gemini API (google genai):  modelo gemini-flash-latest
Function Calling, o modelo decide autonomamente quando e quais funções executar
Pandas:  leitura e consulta da base de dados do cardápio
python-dotenv: gerenciamento seguro de chave de API
▶️ Como rodar localmente
bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/assistente-delivery.git
cd assistente-delivery

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure sua chave de API
# Copie o .env.example para .env e adicione sua chave do Google AI Studio
cp .env.example .env

# 4. Rode o agente
python agente.py
💬 Exemplo de conversa
Você: hamburger com molho ingles, fritas, tomate, alface e carne e uma coca cola média.

Assistente: Olá! Seja muito bem-vindo! 🍔
Não temos exatamente essa combinação, mas temos uma opção deliciosa:
- Hambúrguer Artesanal — R$ 35,00
  (Burguer de 150g, queijo cheddar, bacon crocante e maionese da casa no pão brioche)

Em relação à Coca-Cola, temos a Coca-Cola 350ml — R$ 6,00

💡 Dica do Chef: Para acompanhar, que tal Batata Rústica ou Onion Rings?

Você: quero confirmar

Assistente: Pedido confirmado! 🎉
Hambúrguer Artesanal: R$ 35,00
Coca-Cola 350ml: R$ 6,00
Valor Total: R$ 41,00
📌 Próximos passos
 Adicionar histórico de pedidos por cliente
 Migrar a persistência do cardápio para um banco de dados
 Implantar em nuvem (Bedrock/AgentCore, retomando a proposta original do bootcamp)

Projeto feito por Bruna Ritielli como parte do bootcamp AWS. Agentes de IA em Campo (DIO).