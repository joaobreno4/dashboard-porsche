# Dashboard de Vendas Porsche

Dashboard em HTML (arquivo único) feita a partir da planilha de 100 vendas da Porsche do desafio da DIO. Ela responde três perguntas de negócio, tem filtros e indicadores no topo, e está publicada no GitHub Pages.

**Dashboard publicada:** https://SEU-USUARIO.github.io/dashboard-porsche/
<!-- troque SEU-USUARIO pelo seu usuário do GitHub depois de ligar o Pages -->

![Dashboard completa](docs/dashboard.png)

## As três perguntas de negócio

| # | Pergunta | Por que escolhi | Como a dashboard responde |
|---|----------|-----------------|---------------------------|
| 1 | **Qual família de modelos traz mais receita, e é por volume ou por preço?** | Quem decide estoque e campanha precisa saber se um modelo rende porque vende muito ou porque é caro. São estratégias diferentes. | Barras de receita por família (911, Taycan, Cayenne, Panamera, Macan, 718), com % da receita ao lado de % das vendas e o ticket médio. |
| 2 | **Em quais estados a receita está concentrada?** | Mostra onde vale reforçar concessionária, estoque e marketing, e o quanto o negócio depende de poucos mercados. | Barras dos 8 estados que mais faturam, com o resto agrupado em "Demais". |
| 3 | **Quanto da receita vendida ainda não virou carro entregue?** | Venda fechada não é dinheiro garantido: carro parado em aprovação ou cancelado é receita em risco. | Barra segmentada com 4 etapas (Entregue, A caminho, Aguardando aprovação, Cancelada), com valor, % e quantidade em cada uma. |

O que a base inteira mostra (sem filtro):

- **911** responde por **33% da receita** com só **23% das vendas**, ou seja, o peso vem do preço (ticket médio de US$ 185,8 mil). O **Macan** é o contrário: 17% das vendas e só 10% da receita.
- **TX, CA e AZ** somam **37% da receita**, mas as vendas estão espalhadas por 33 estados.
- Só **40% da receita já foi entregue**. São US$ 7,12 mi em aberto, dos quais US$ 3,21 mi ainda aguardam aprovação, e 7 vendas foram canceladas (US$ 625,3 mil).

## Indicadores e filtros

- **Indicadores de topo:** vendas, receita, ticket médio (com o menor e o maior preço) e % da receita já entregue.
- **Filtros:** família, modelo, estado, cidade, ano do modelo e método de pagamento. Modelo depende da família escolhida e cidade depende do estado.
- **Clique nas barras:** clicar numa família ou num estado aplica o filtro, e clicar de novo tira.
- **Tabela do recorte:** no fim da página, com as vendas filtradas, ordenável por coluna.

### Exemplo de filtro aplicado: Estado = CA e Família = 911

![Filtro CA + 911](docs/filtro-ca-911.png)

Com o filtro, sobram 3 vendas (US$ 553,4 mil). Os gráficos 1 e 2 continuam mostrando todas as famílias e todos os estados, com o item filtrado destacado, para dar contexto. Na Califórnia, o 911 tem 28% da receita com 19% das vendas, então o padrão "peso do preço" se repete.

## Tratamento da base antes de ir para a IA

O script [`data/tratamento.py`](data/tratamento.py) lê a planilha e gera [`data/porsche_tratada.csv`](data/porsche_tratada.csv) e [`data/vendas.json`](data/vendas.json), que é o que vai embutido no HTML.

1. **Só colunas sanitizadas.** As versões cruas (`$121k`, `twenty twenty four`, `delivered!!!`) foram descartadas.
2. **Preço, ano e milhagem viraram número.** Os valores sanitizados vinham como texto (`"79500.00"`, `"2022"`).
3. **Dados pessoais fora.** `customer_name` e `salesperson` foram removidos, porque a base fica embutida no HTML público e nenhuma pergunta precisa deles. A planilha original também não foi para o repositório.
4. **Família do modelo.** Os 40 modelos foram agrupados pela primeira palavra (911, 718, Cayenne, Macan, Panamera, Taycan). Com 100 vendas, 40 modelos dão 1 a 4 vendas cada, pouco para comparar.
5. **Status agrupados.** Os 10 status sanitizados viraram 4 etapas de negócio:
   - Entregue = Delivered
   - A caminho = In Transit, Shipped, Awaiting Delivery, Awaiting Pickup
   - Aguardando aprovação = Pending, Pending Approval, Pending Review, Awaiting Review
   - Cancelada = Cancelled
6. **Pagamento traduzido** para português (Wire Transfer → Transferência (wire), Financing → Financiamento etc.).
7. **Datas de venda conferidas.** 24 vendas têm data `INVALID` (como 30/02 e 31/04) e 17 têm data no futuro (até 2027). Por isso a dashboard **não tem gráfico por data de venda**, e o filtro de ano usa o **ano do modelo**, que veio completo. As datas aparecem na tabela, marcadas como inválidas ou futuras.

## Como foi gerada: ferramenta e prompt

Usei o caminho do **agente com skill**: o Claude, com uma skill de visualização de dados (regras de escolha de gráfico, cor e acessibilidade). Ele recebeu a planilha anexada e o texto do desafio, tratou a base com Python e montou o HTML.

<!-- Se você também fizer pelo ChatGPT com Canvas, acrescente aqui a comparação entre os dois caminhos. -->

**Prompt inicial** (o enunciado do desafio + a planilha), cujos pontos principais eram:

> Uma dashboard em HTML, arquivo único, com três perguntas de negócio respondidas por gráfico ou indicador, filtros de modelo, cidade, ano e método de pagamento, indicadores de topo como total de vendas e receita, e um visual coerente com paleta e tipografia definidas. Usar só as colunas sanitizadas, com preço e ano como número.

**O que mudou até a versão final:**

1. **Perguntas.** A primeira ideia para a pergunta 3 era "como o cliente paga". Troquei por "quanto da receita ainda não foi entregue", porque dá para agir em cima dela. Pagamento virou filtro.
2. **Modelo → família.** Os 40 modelos geravam barras com 1 a 4 vendas cada, então agrupei por família, e o modelo virou filtro.
3. **Sem série temporal.** Com 41% das datas inválidas ou no futuro, um gráfico por mês seria enganoso.
4. **Correção de bug.** Com o filtro de estado ligado, o gráfico de estados mostrava só o estado escolhido. Ele passou a ignorar o próprio filtro e destacar o selecionado.
5. **Celular.** As barras ficavam espremidas e todas do mesmo tamanho. Ajustei a largura das colunas e o tamanho dos números.

**Visual:** fundo cinza-quente, cartões brancos, tipografia Archivo / Archivo Narrow (números), vermelho escuro (`#b3001b`) como cor única das barras, e cores de status (verde, azul, amarelo, vermelho) sempre acompanhadas de ícone e rótulo.

## Estrutura do repositório

```
index.html              ← a dashboard (arquivo único, dados embutidos)
data/tratamento.py      ← tratamento da planilha
data/porsche_tratada.csv← base tratada
data/vendas.json        ← base tratada em JSON (embutida no HTML)
src/template.html       ← HTML sem os dados
src/build.py            ← junta template + vendas.json → index.html
docs/                   ← prints da dashboard
```

Para refazer: baixe a planilha do desafio, salve como `data/porsche_base.xlsx` e rode:

```bash
pip install openpyxl
cd data && python tratamento.py porsche_base.xlsx && cd ..
python src/build.py
```

## Publicação

1. Criar o repositório público `dashboard-porsche` (em minúsculas, sem acento).
2. Subir os arquivos deste projeto, com o `index.html` na raiz.
3. Em **Settings → Pages**, escolher *Deploy from a branch*, branch `main`, pasta `/ (root)`.
4. Esperar 1 a 2 minutos e abrir `https://SEU-USUARIO.github.io/dashboard-porsche/`.
