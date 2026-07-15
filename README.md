# 📝 EssayInsight-AI

Sistema inteligente para correção automática de redações utilizando Inteligência Artificial, dashboards analíticos e banco de dados.

O sistema avalia redações com base nas cinco competências do ENEM, gera feedback personalizado, acompanha a evolução do aluno e envia automaticamente um relatório completo por e-mail.

---

# 🚀 Visão Geral

O EssayInsight-AI automatiza todo o processo de avaliação de redações.

Após o envio do texto, a IA realiza a análise, calcula as notas de cada competência, produz recomendações detalhadas e disponibiliza todas as informações em um dashboard atualizado em tempo real.

---

# 📌 Problema

A correção manual de redações demanda tempo, padronização e conhecimento especializado.

Além disso, acompanhar a evolução dos alunos ao longo do tempo torna-se difícil quando os registros estão dispersos.

---

# 💡 Solução

O sistema automatiza completamente esse processo.

Funcionalidades:

- 📄 Upload da redação
- 🤖 Correção automática por IA
- ⭐ Avaliação das cinco competências
- 📊 Nota geral
- 💬 Feedback personalizado
- 📈 Dashboard em tempo real
- 📚 Histórico de redações
- 📉 Evolução do desempenho
- 📄 Exportação em PDF
- 📧 Envio automático por e-mail
- 🗄 Banco de dados PostgreSQL/MySQL
- 🌐 Deploy online

---

# 🏗 Arquitetura

```mermaid
flowchart LR

A[📄 Upload da Redação]

B[⚙️ Processamento]

C[🤖 IA Generativa]

D[⭐ Avaliação das 5 Competências]

E[💬 Feedback Inteligente]

F[🗄 Banco de Dados]

G[📊 Dashboard Flask]

H[📄 Relatório PDF]

I[📧 Envio por E-mail]

J[📈 Histórico e Evolução]

A --> B
B --> C
C --> D
D --> E
E --> F
F --> G
F --> H
F --> I
F --> J
```

---

# ⚙️ Pipeline

```text
Upload da redação

↓

IA analisa o texto

↓

Notas das cinco competências

↓

Nota final

↓

Feedback personalizado

↓

Salvamento no banco

↓

Dashboard atualizado

↓

Geração do PDF

↓

Envio automático por e-mail
```

---

# 🛠 Tecnologias

- Python
- Flask
- PostgreSQL / MySQL
- OpenAI
- Google Gemini
- Pandas
- Plotly
- HTML
- CSS
- JavaScript

---

# 📊 Funcionalidades

## Inteligência Artificial

- Correção automática
- Feedback detalhado
- Recomendações por competência

---

## Dashboard

- Histórico de redações
- Evolução do aluno
- Estatísticas gerais
- Gráficos interativos
- Comparação entre avaliações

---

## Relatórios

- Exportação em PDF
- Envio automático por e-mail

---

# 📸 Screenshots

## Workflow

![Workflowl](assets/images/workflow.png)

---

## Tela para o Arquivo Redação

![redação](assets/images/arquivo-redacao.png)

---

## Redação(.txt)

![Redacao](assets/images/redacao.png)

---

## Tela Email

![Email](assets/images/email.png)

---

## Arquivo Gerado para o Email

![arquivoe](assets/images/arquivoe.png)

---

## Dashboard

![Dashboard](assets/images/tela1.png)
![Dashboard](assets/images/tela2.png)
![Dashboard](assets/images/tela3.png)

---

# 🎥 Demonstração

![Demo](assets/gifs/demo.gif)

---

# 📈 Benefícios

- Correção rápida
- Feedback padronizado
- Acompanhamento da evolução
- Histórico centralizado
- Relatórios automáticos
- Economia de tempo

---

# 🚀 Como executar

Clone o projeto

```bash
git clone https://github.com/DaviSantos-23/EssayInsight-AI.git
```

Instale as dependências

```bash
pip install -r requirements.txt
```

Configure as variáveis de ambiente.

Execute:

```bash
python app.py
```

---

# 🎯 Melhorias Futuras

- Login de professores e alunos
- Painel administrativo
- Exportação em Excel
- API REST
- Comparação entre turmas
- Ranking dos alunos

---

# 👨‍💻 Autor

## Davi Santos

🎓 Ciência da Computação — UFS

Python • IA Generativa • Flask • PostgreSQL • Ciência de Dados