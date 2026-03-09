
# Web Scraping Imobiliário — OLX Comercial RJ

## Descrição

Este projeto realiza web scraping de anúncios de **imóveis comerciais para aluguel no estado do Rio de Janeiro** na plataforma OLX.

O processo foi dividido em três etapas principais para tornar o scraping mais estável e permitir execução paralela:

1. Coleta de links dos anúncios
2. Coleta de detalhes de cada imóvel
3. Consolidação dos dados em um dataset final

Esse fluxo reduz bloqueios da plataforma e permite escalar a coleta de dados.

---

# Requisitos

Instale as dependências:

```

pip install -r requirements.txt

```

Dependências principais:

- Python
- Selenium
- Pandas

Também é necessário possuir o **Microsoft Edge WebDriver** compatível com sua versão do navegador.

O arquivo deve estar localizado em:

```

WebDriver/msedgedriver.exe

```

---

# Estrutura do Projeto

```

WebScraping-Imobiliario
│
├── model
│   ├── driver.py
│   ├── link_collector.py
│   └── property_details.py
│
├── csv
│   ├── olx_links.csv
│   ├── olx_details_*.csv
│   └── olx_comercial_rj_details_final.csv
│
├── run_links.py
├── run_details.py
├── merge_olx_csv.py

```

---

# Etapas de Execução

O pipeline completo deve ser executado **nesta ordem**.

---

# 1️⃣ Coletar links dos anúncios

Script:

```

run_links.py

```

Este script:

- abre o navegador utilizando Selenium
- navega pelas páginas de imóveis comerciais da OLX
- coleta os links de todos os anúncios encontrados
- salva os links no arquivo:

```

csv/olx_links.csv

```

Executar:

```

python run_links.py

```

Após essa etapa você terá apenas os **links dos anúncios**, sem os detalhes.

---

# 2️⃣ Coletar detalhes dos imóveis

Script:

```

run_details.py

```

Este script:

- lê o arquivo `olx_links.csv`
- abre cada anúncio individualmente
- extrai os dados do imóvel

Campos coletados incluem:

- ID do anúncio
- URL
- título do anúncio
- tipo do imóvel
- preço
- metragem
- número de banheiros
- vagas de garagem
- valor do condomínio
- valor do IPTU
- bairro
- cidade
- timestamp da coleta

Os resultados são salvos em múltiplos arquivos:

```

csv/olx_details_<process_id>.csv

```

Esses arquivos são separados para permitir execução em **múltiplos terminais simultaneamente**, acelerando a coleta.

Executar:

```

python run_details.py

```

Opcionalmente, você pode abrir **vários terminais** rodando este script ao mesmo tempo.

---

# 3️⃣ Consolidar os dados

Script:

```

merge_olx_csv.py

```

Este script:

- lê todos os arquivos gerados na etapa anterior

```

olx_details_*.csv

```

- junta todos os dados
- remove duplicações
- gera o dataset final:

```

csv/olx_comercial_rj_details_final.csv

```

Executar:

```

python merge_olx_csv.py

```

---

# Resultado Final

O arquivo final conterá o dataset consolidado de imóveis comerciais coletados:

```

csv/olx_comercial_rj_details_final.csv

```

Esse scraping pode ser utilizado para:

- análise de mercado imobiliário
- cálculo de preço por m²
- estudos de distribuição de imóveis por bairro
- construção de dashboards
- modelagem de dados imobiliários

---

# Observação

Este projeto foi desenvolvido para fins educacionais e de análise de dados utilizando informações publicamente disponíveis nos anúncios da plataforma.

