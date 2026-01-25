# Demo: S3 Tables + S3 Vectors com Dados TSE 2024

Demonstração de Data Lake com 3 camadas utilizando **AWS S3 Tables** e **S3 Vectors** para análise de dados eleitorais brasileiros.

## Visão Geral

Esta demo implementa uma arquitetura moderna de Data Lake usando os novos serviços da AWS:

- **S3 Tables**: Armazenamento de dados tabulares com Apache Iceberg
- **S3 Vectors**: Armazenamento e busca vetorial para embeddings
- **Dados TSE**: Eleições Municipais 2024 (dados públicos)

### Arquitetura de 3 Camadas

```
┌─────────────────────────────────────────────────────────────────┐
│                   DATA LAKE - 3 CAMADAS                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐    ┌───────────────┐    ┌─────────────────┐  │
│  │    RAW       │───►│   TRUSTED     │───►│   ANALYTICS     │  │
│  │    Layer     │    │    Layer      │    │     Layer       │  │
│  │              │    │               │    │                 │  │
│  │ • CSV bruto  │    │ • Parquet     │    │ • Embeddings    │  │
│  │ • TSE 2024   │    │ • Iceberg     │    │ • FAISS Index   │  │
│  │ • Partição   │    │ • Agregações  │    │ • Semantic      │  │
│  │   por data   │    │ • Rankings    │    │   Search        │  │
│  └──────────────┘    └───────────────┘    └─────────────────┘  │
│                                                                 │
│  s3://...-raw         s3://...-trusted    s3://...-analytics   │
└─────────────────────────────────────────────────────────────────┘
```

## Tecnologias Utilizadas

| Tecnologia | Descrição |
|------------|-----------|
| **AWS S3 Tables** | Armazenamento otimizado para dados tabulares com Apache Iceberg |
| **AWS S3 Vectors** | Armazenamento nativo de embeddings vetoriais |
| **Apache Iceberg** | Formato de tabela open-source para analytics |
| **Sentence Transformers** | Modelo `all-MiniLM-L6-v2` para embeddings (384 dimensões) |
| **FAISS** | Biblioteca de busca vetorial eficiente |
| **Dados TSE** | Tribunal Superior Eleitoral - Eleições 2024 |

## Pré-requisitos

### AWS

- **Conta AWS**: 898423169247
- **Região**: us-east-1 (obrigatório para S3 Tables/Vectors)
- **Permissões IAM necessárias**:
  ```
  s3:CreateBucket
  s3:PutObject
  s3:GetObject
  s3:PutBucketTagging
  s3tables:CreateTableBucket
  s3tables:CreateNamespace
  s3tables:CreateTable
  sts:GetCallerIdentity
  ```

### Python

- Python 3.8 ou superior
- pip (gerenciador de pacotes)

## Instalação

### 1. Clone o Repositório

```bash
git clone <url-do-repositorio>
cd demo-s3-tables-vectors
```

### 2. Crie o Ambiente Virtual

```bash
# Windows
python -m venv myenv
myenv\Scripts\activate

# Linux/Mac
python3 -m venv myenv
source myenv/bin/activate
```

### 3. Instale as Dependências

```bash
pip install -r requirements.txt
```

### 4. Configure o AWS CLI

```bash
# Criar profile dedicado para a demo
aws configure --profile demo-s3-tables

# Será solicitado:
# AWS Access Key ID: [sua-access-key]
# AWS Secret Access Key: [sua-secret-key]
# Default region name: us-east-1
# Default output format: json
```

### 5. Verifique a Configuração

```bash
# Verificar se está na conta correta
aws sts get-caller-identity --profile demo-s3-tables

# Saída esperada:
# {
#     "Account": "898423169247",
#     ...
# }
```

### 6. Exporte o Profile

```bash
# Windows (PowerShell)
$env:AWS_PROFILE="demo-s3-tables"

# Windows (CMD)
set AWS_PROFILE=demo-s3-tables

# Linux/Mac
export AWS_PROFILE=demo-s3-tables
```

## Estrutura do Projeto

```
demo-s3-tables-vectors/
├── data/
│   ├── tse_sample.csv                     # Dataset preparado (7.8 MB)
│   └── votacao_candidato_munzona_2024.zip # Dados originais TSE (48 MB)
├── demo_tse_complete.py      # Demo principal interativa
├── setup_infrastructure.py   # Cria buckets S3 e configuração
├── prepare_tse_dataset.py    # Prepara dados do ZIP (opcional)
├── demo_config.json          # Config gerada automaticamente
├── requirements.txt          # Dependências Python
├── README.md                 # Esta documentação
└── WEBINAR_ROTEIRO.md        # Roteiro para apresentações
```

## Execução

### Passo 1: Setup da Infraestrutura

Cria os buckets S3 necessários na AWS:

```bash
python setup_infrastructure.py
```

**Saída esperada:**
```
🏗️  Criando estrutura de buckets...
✅ Bucket criado: cuesta-demo-datalake-898423169247-YYYYMMDD-raw (raw layer)
✅ Bucket criado: cuesta-demo-datalake-898423169247-YYYYMMDD-trusted (trusted layer)
✅ Bucket criado: cuesta-demo-datalake-898423169247-YYYYMMDD-analytics (analytics layer)
📊 Configurando S3 Tables...
🔍 Configurando S3 Vectors...
🎉 Infraestrutura criada com sucesso!
```

Este script gera o arquivo `demo_config.json` com as configurações dos buckets.

### Passo 2: Preparar Dados (Opcional)

Se quiser regenerar o dataset de exemplo a partir do ZIP original:

```bash
python prepare_tse_dataset.py
```

> **Nota**: O arquivo `data/tse_sample.csv` já está incluído no repositório.

### Passo 3: Executar a Demo

```bash
python demo_tse_complete.py
```

A demo é interativa e guia você por cada etapa com pausas para explicações.

## Arquitetura Detalhada

### Camada 1: RAW (Dados Brutos)

**Objetivo**: Ingestão de dados sem transformações

- Recebe CSV bruto do TSE
- Organiza por partição de data (`YYYY/MM/DD/HHmmss`)
- Preserva dados originais para auditoria

**Bucket**: `s3://...-raw/raw/tse/eleicoes_2024/{timestamp}/candidatos.csv`

### Camada 2: TRUSTED (Dados Processados)

**Objetivo**: Dados limpos e enriquecidos

Transformações aplicadas:
- Cálculo de percentual de votos por município
- Ranking de candidatos dentro de cada município
- Classificação de situação (ELEITO, SUPLENTE, NÃO ELEITO)
- Metadados de qualidade e processamento

**Formato**: Apache Parquet (compatível com Iceberg)
**Bucket**: `s3://...-trusted/iceberg/eleicoes/data.parquet`

**Exemplo de Query Athena**:
```sql
SELECT
    SG_PARTIDO,
    COUNT(*) as total_candidatos,
    SUM(QT_VOTOS_NOMINAIS) as total_votos,
    SUM(CASE WHEN situacao_simplificada = 'ELEITO' THEN 1 ELSE 0 END) as eleitos
FROM eleicoes_trusted
GROUP BY SG_PARTIDO
ORDER BY total_votos DESC
LIMIT 10;
```

### Camada 3: ANALYTICS (Embeddings e Busca Semântica)

**Objetivo**: Busca inteligente de candidatos

- Gera embeddings dos perfis de candidatos
- Usa modelo `all-MiniLM-L6-v2` (384 dimensões)
- Indexa com FAISS para busca rápida
- Permite queries em linguagem natural

**Bucket**: `s3://...-analytics/vectors/candidatos_embeddings.pkl`

**Exemplos de Queries Semânticas**:
```
"candidatos de partidos de esquerda eleitos em Roraima"
"vereadores do partido republicanos que receberam muitos votos"
"candidatos de coligações com PT em municípios pequenos"
```

## Análise de Custos

### Comparativo Mensal (500 candidatos)

| Solução | Storage | Queries | Total/Mês |
|---------|---------|---------|-----------|
| **S3 Tables + Vectors** | $0.05 | $2.00 | **$2.05** |
| Pinecone (equivalente) | - | - | **$70.00** |

### ROI

- **Economia mensal**: $67.95 (97%)
- **Economia anual**: $815.40

## Troubleshooting

### Erro: "Config não encontrado"

```
❌ Config não encontrado. Execute setup_infrastructure.py primeiro!
```

**Solução**: Execute `python setup_infrastructure.py` antes da demo.

### Erro: "Access Denied" no S3

```
botocore.exceptions.ClientError: An error occurred (AccessDenied)
```

**Soluções**:
1. Verifique se o AWS_PROFILE está configurado
2. Confirme que está na conta correta (898423169247)
3. Verifique permissões IAM

### Erro: "S3 Tables não disponível"

```
⚠️ S3 Tables pode não estar disponível em sua região ainda
```

**Solução**: Use região us-east-1 (obrigatório).

### Erro: Modelo de ML não baixa

```
Error downloading sentence-transformers model
```

**Soluções**:
1. Verifique conexão com internet
2. Execute: `pip install --upgrade sentence-transformers`

## Referências

- [AWS S3 Tables Documentation](https://docs.aws.amazon.com/s3/latest/userguide/s3-tables.html)
- [AWS S3 Vectors Preview](https://aws.amazon.com/s3/features/vectors/)
- [Apache Iceberg](https://iceberg.apache.org/)
- [Sentence Transformers](https://www.sbert.net/)
- [FAISS - Facebook AI Similarity Search](https://github.com/facebookresearch/faiss)
- [Dados TSE - Portal de Dados Abertos](https://dadosabertos.tse.jus.br/)

## Licença

Este projeto utiliza dados públicos do Tribunal Superior Eleitoral (TSE) para fins educacionais e de demonstração.
