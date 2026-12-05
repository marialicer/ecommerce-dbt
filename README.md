# E-commerce Analytics: dbt + Airflow

Pipeline de transformação de dados de e-commerce, com modelagem em camadas no **dbt**, testes automatizados de qualidade e orquestração diária com **Apache Airflow**.

## Contexto e objetivo

Dados brutos de e-commerce (pedidos, itens, clientes, produtos) não servem para análise direta: têm chaves duplicadas, relacionamentos soltos e nenhuma garantia de qualidade.

O objetivo foi construir um pipeline que:

1. transforma os dados brutos em tabelas analíticas confiáveis;
2. valida a qualidade automaticamente a cada execução;
3. roda sozinho, todos os dias, sem intervenção manual;
4. gera documentação atualizada do modelo de dados.

## Arquitetura

```mermaid
flowchart LR
    A[Dados brutos<br/>seeds / Postgres] --> B[dbt: stage<br/>limpeza e padronização]
    B --> C[dbt: intermediate<br/>joins e regras de negócio]
    C --> D[dbt: mart<br/>fatos e dimensões]
    D --> E[(PostgreSQL)]
    F[Airflow<br/>agendamento diário] -->|dbt build| B
    F -->|dbt docs generate| G[Documentação<br/>e linhagem]
    E -.próxima etapa.-> H[Power BI]
```

**Stack:** dbt · PostgreSQL · Apache Airflow 3.1 · Docker Compose

## Como o dbt foi estruturado

O projeto tem 11 models, 1 snapshot, 1 seed e 21 testes, organizados em camadas:

| Camada | Papel |
|---|---|
| `stage` | Leitura dos dados brutos com limpeza dos dados e padronização, sem regra de negócio |
| `intermediate` | Junção das entidades de pedidos e itens, preparando os dados para o modelo analítico |
| `mart` | Modelo dimensional consumido pela análise: fatos (`fct_pedidos`, `fct_pedidos_itens`) e dimensões (`dim_clientes`, `dim_produtos`) |

**Decisões de modelagem**
- Modelo dimensional (fatos e dimensões) para facilitar consumo em BI.
- `ref()` entre os models, para o dbt montar o grafo de dependências e executar na ordem certa.
- Testes `not_null`, `unique` e `relationships` nas chaves, garantindo integridade entre fatos e dimensões.
- Snapshot para manter histórico de mudanças.

## Como o Airflow orquestra

A DAG `ecommerce_dbt` roda diariamente com duas tasks:

```
dbt_build  →  dbt_docs_generate
```

- **`dbt build`** executa seed, snapshot, models e testes numa única chamada, respeitando as dependências. Se um teste falha, o processo para e a falha fica registrada.
- **`dbt docs generate`** só roda se o build passou, então a documentação nunca reflete um estado quebrado.

## Resultados

- Pipeline diário e automatizado, com execução registrada no Airflow.
- 21 testes de qualidade executados a cada rodada.
- Documentação e linhagem de dados geradas automaticamente.
- [ajuste: ex.: tempo de execução do pipeline, nº de linhas das tabelas mart]

## Próximas etapas

- [ ] **Dashboard no Power BI** consumindo as tabelas da camada `mart`.
- [ ] **Alertas de falha por e-mail** (SMTP) via callback do Airflow.