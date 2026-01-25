# Roteiro de Webinar: S3 Tables + S3 Vectors

**Duração Total**: 30 minutos
**Público**: Desenvolvedores e Engenheiros de Dados
**Formato**: Demo ao vivo com Console AWS

---

## Checklist Pré-Webinar (5 minutos antes)

### Ambiente Local
- [ ] Terminal aberto com ambiente virtual ativado
- [ ] `AWS_PROFILE=demo-s3-tables` configurado
- [ ] Testar: `aws sts get-caller-identity` (deve mostrar conta 898423169247)
- [ ] Demo testada: `python demo_tse_complete.py` funciona

### Console AWS
- [ ] Logado na conta 898423169247
- [ ] Região **us-east-1** selecionada
- [ ] Abas preparadas:
  - Aba 1: Console S3 (https://s3.console.aws.amazon.com/s3/buckets)
  - Aba 2: Terminal local
  - Aba 3: Slides/Apresentação (opcional)

### Buckets Verificados
- [ ] Bucket `-raw` existe e está vazio (ou limpo)
- [ ] Bucket `-trusted` existe
- [ ] Bucket `-analytics` existe

---

## Roteiro Detalhado

### 1. Abertura (2 minutos) `00:00 - 02:00`

**Talking Points:**
> "Bem-vindos! Hoje vamos explorar dois novos serviços da AWS que vão revolucionar como construímos Data Lakes: S3 Tables e S3 Vectors."

> "Vamos usar dados reais do TSE - Tribunal Superior Eleitoral - das eleições municipais de 2024 para demonstrar uma arquitetura moderna de 3 camadas."

**Mostrar slide/diagrama:**
```
RAW → TRUSTED → ANALYTICS
 │        │          │
CSV    Iceberg   Embeddings
```

---

### 2. Contexto e Problema (3 minutos) `02:00 - 05:00`

**Talking Points:**

> "Antes de S3 Tables, construir um Data Lake com Apache Iceberg exigia muita infraestrutura: EMR, Glue Catalog, Spark..."

> "Para busca semântica, precisávamos de serviços externos como Pinecone, Weaviate, custando $70+ por mês mesmo para casos simples."

> "Agora, com S3 Tables e S3 Vectors, temos tudo nativo no S3, com integração perfeita e custos até 97% menores."

**Pontos-chave:**
- Complexidade de Data Lakes tradicionais
- Custos elevados de Vector DBs
- Solução: serviços nativos AWS

---

### 3. Arquitetura (5 minutos) `05:00 - 10:00`

**Talking Points:**

> "Nossa arquitetura tem 3 camadas, cada uma em um bucket S3 separado."

**Explicar cada camada:**

| Camada | Bucket | Formato | Propósito |
|--------|--------|---------|-----------|
| **RAW** | `-raw` | CSV | Dados brutos, imutáveis |
| **TRUSTED** | `-trusted` | Parquet/Iceberg | Dados processados, analytics |
| **ANALYTICS** | `-analytics` | Embeddings | Busca semântica |

**[CONSOLE AWS] Ação:**
1. Abrir Console S3
2. Mostrar os 3 buckets criados
3. Destacar naming convention: `cuesta-demo-datalake-{account}-{date}-{layer}`
4. Mostrar tags de cada bucket (Layer, Project, Environment)

**Screenshot sugerido:** Lista de buckets com tags visíveis

---

### 4. Demo Parte 1: Raw Layer (5 minutos) `10:00 - 15:00`

**Talking Points:**

> "Vamos começar ingerindo dados brutos do TSE. São dados de candidatos das eleições municipais 2024 - vereadores, prefeitos, etc."

**[TERMINAL] Ação:**
```bash
python demo_tse_complete.py
# Pressionar ENTER para iniciar
# Aguardar upload da camada RAW
```

**Explicar enquanto executa:**
> "O script está lendo o CSV com dados de candidatos de Roraima, Acre e Amapá - cerca de 30 mil registros."

> "Observe a estrutura de partição por timestamp: `raw/tse/eleicoes_2024/YYYY/MM/DD/HHmmss/`"

**[CONSOLE AWS] Ação:**
1. Navegar para bucket `-raw`
2. Entrar em `raw/tse/eleicoes_2024/{data atual}/`
3. Mostrar arquivo `candidatos.csv`
4. Clicar para ver propriedades (tamanho, metadata)

**Screenshot sugerido:** Navegação no bucket raw mostrando estrutura de pastas

**Talking Points:**
> "Dados brutos preservados na forma original. Isso é essencial para auditoria e reprocessamento futuro."

---

### 5. Demo Parte 2: Trusted Layer (5 minutos) `15:00 - 20:00`

**[TERMINAL] Ação:**
```bash
# Pressionar ENTER para continuar para TRUSTED layer
```

**Explicar transformações:**
> "Agora aplicamos transformações nos dados:"
> - Cálculo de percentual de votos por município
> - Ranking de candidatos
> - Classificação: ELEITO, SUPLENTE, NÃO ELEITO
> - Conversão para formato Parquet (Iceberg)

**[CONSOLE AWS] Ação:**
1. Navegar para bucket `-trusted`
2. Entrar em `iceberg/eleicoes/`
3. Mostrar arquivo `data.parquet`
4. Destacar: "Formato Parquet - colunar, comprimido, otimizado para queries"

**Talking Points:**

> "S3 Tables gerencia metadados Iceberg automaticamente. Sem precisar de Glue Catalog separado."

> "Com Athena, podemos fazer queries SQL diretamente:"

**Mostrar query exemplo:**
```sql
SELECT SG_PARTIDO, COUNT(*) as candidatos, SUM(QT_VOTOS_NOMINAIS) as votos
FROM eleicoes_trusted
GROUP BY SG_PARTIDO
ORDER BY votos DESC;
```

---

### 6. Demo Parte 3: Analytics Layer (5 minutos) `20:00 - 25:00`

**[TERMINAL] Ação:**
```bash
# Pressionar ENTER para continuar para ANALYTICS layer
```

**Talking Points:**

> "Agora a parte mais interessante: geramos embeddings dos perfis de candidatos usando Sentence Transformers."

> "Cada candidato vira um vetor de 384 dimensões que captura o significado semântico do perfil."

**Explicar enquanto processa:**
> "Modelo all-MiniLM-L6-v2 - leve, rápido, multilingual."

> "500 candidatos processados em segundos."

**[TERMINAL] Ação:**
```bash
# Pressionar ENTER para demonstrar BUSCA SEMÂNTICA
```

**Demo de Busca Semântica ao Vivo:**

> "Agora podemos fazer perguntas em linguagem natural:"

Query 1: `"candidatos de partidos de esquerda eleitos em Roraima"`
> "Veja como encontra candidatos do PT, PSOL, etc. que foram eleitos em RR."

Query 2: `"vereadores do partido republicanos que receberam muitos votos"`
> "Encontra candidatos do Republicanos com alta votação."

Query 3: `"candidatos de coligações com PT em municípios pequenos"`
> "Busca por coligações, não apenas partido direto."

**[CONSOLE AWS] Ação:**
1. Navegar para bucket `-analytics`
2. Entrar em `vectors/`
3. Mostrar arquivo `candidatos_embeddings.pkl`

**Talking Points:**
> "S3 Vectors permite armazenar e indexar esses vetores nativamente, sem infraestrutura adicional."

---

### 7. Custos e ROI (3 minutos) `25:00 - 28:00`

**[TERMINAL] Ação:**
```bash
# Pressionar ENTER para ver MÉTRICAS finais
```

**Mostrar tabela de custos:**

| Solução | Custo Mensal |
|---------|--------------|
| S3 Tables + Vectors | **$2.05** |
| Pinecone | $70.00 |

**Talking Points:**

> "97% de economia! Para 500 candidatos, pagamos cerca de 2 dólares por mês."

> "Escala linearmente: 50 mil candidatos ainda seria menos de $20/mês."

> "Compare com Pinecone que começa em $70/mês no plano starter."

**Enfatizar:**
- Zero infraestrutura para gerenciar
- Pay-per-use
- Integração nativa com ecossistema AWS

---

### 8. Encerramento e Q&A (2 minutos) `28:00 - 30:00`

**Resumo - Talking Points:**

> "Recapitulando o que vimos hoje:"

1. **Data Lake 3 camadas** com S3 Tables
2. **Apache Iceberg** nativo no S3
3. **Busca semântica** com S3 Vectors
4. **97% economia** vs soluções tradicionais
5. **Dados reais** do Brasil (TSE 2024)

**Call to Action:**

> "O código está disponível no repositório. Podem clonar e experimentar com a própria conta AWS."

> "S3 Tables já está GA. S3 Vectors está em preview - solicitem acesso!"

**Links para compartilhar:**
- Documentação S3 Tables
- Preview S3 Vectors
- Repositório da demo

---

## FAQ Esperadas

### "S3 Vectors já está disponível?"
> "Está em preview. Você pode solicitar acesso pela console AWS. A demo simula o comportamento esperado usando FAISS localmente."

### "Funciona com outros modelos de embedding?"
> "Sim! Qualquer modelo que gere vetores de dimensão fixa. OpenAI Ada, Cohere, ou modelos locais como esse MiniLM."

### "Posso usar com dados maiores?"
> "Absolutamente. S3 Tables suporta petabytes. Para a busca vetorial, você pode particionar os índices ou usar aproximações como HNSW."

### "E a latência da busca semântica?"
> "Com índices FAISS ou S3 Vectors nativos, queries retornam em milissegundos mesmo com milhões de vetores."

### "Preciso de Athena para queries?"
> "Athena é uma opção. Também funciona com Spark, Trino, ou qualquer engine que suporte Iceberg."

---

## Notas Técnicas para o Apresentador

### Se der erro no setup:
```bash
# Verificar credenciais
aws sts get-caller-identity --profile demo-s3-tables

# Recriar buckets se necessário
python setup_infrastructure.py
```

### Se demo travar:
- Ctrl+C para interromper
- Reiniciar com `python demo_tse_complete.py`
- Dados do TSE já estão no repositório, não precisa baixar

### Backup: Se não conseguir executar ao vivo
- Screenshots dos resultados salvos
- Mostrar código explicando o que faria
- Console AWS sempre funciona para mostrar buckets

---

## Arquivos da Demo

| Arquivo | Descrição |
|---------|-----------|
| `setup_infrastructure.py` | Cria buckets (executar antes) |
| `demo_tse_complete.py` | Demo principal |
| `data/tse_sample.csv` | Dataset de candidatos |
| `demo_config.json` | Config gerada pelo setup |
