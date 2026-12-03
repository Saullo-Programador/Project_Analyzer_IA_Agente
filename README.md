# AI Software Project Analyzer — MVP

Analisa um projeto local (Android, Flutter, backend, etc.), detecta
tecnologias, faz uma análise leve de navegação e gera um relatório
em Markdown, usando um modelo de IA **local via Ollama**.

Nada do código do projeto analisado é enviado para fora da sua
máquina — o próprio Ollama roda 100% localmente.

## O que esse MVP faz

1. Você informa o caminho de uma pasta de projeto.
2. O backend escaneia a pasta (ignorando `node_modules`, `.git`,
   `build`, imagens, etc.).
3. Detecta linguagens/frameworks por heurística (sem LLM, é
   determinístico).
4. Detecta possíveis "telas" pelo nome do arquivo e verifica se
   cada uma é referenciada em algum outro arquivo (heurística
   simples de tela órfã).
5. Monta um resumo condensado (não o projeto inteiro) e manda pro
   modelo local via Ollama.
6. Gera `reports/<projeto>_<data>.md` e mostra na tela.

## Pré-requisitos

- Python 3.11+
- Node.js 18+ (para o NextJs)
- [Ollama](https://ollama.com) instalado

## 1. Baixar um modelo no Ollama

Um modelo pequeno já funciona bem para esse tipo de análise
estruturada (o prompt já entrega os dados prontos, o modelo só
precisa organizar e comentar):

```bash
ollama pull llama3.2:3b
```

Se sua máquina aguentar mais, `qwen2.5:7b` costuma dar respostas
mais completas. Pra trocar o modelo padrão, defina a variável de
ambiente `OLLAMA_MODEL` antes de subir o backend.

Deixe o Ollama rodando:

```bash
ollama serve
```

## 2. Rodar o backend (FastAPI)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

pip install -r requirements.txt

# opcional: trocar o modelo padrão
set OLLAMA_MODEL=qwen2.5:7b    # Windows (cmd)
# export OLLAMA_MODEL=qwen2.5:7b   # Linux/Mac

python -m uvicorn app.main:app --reload --port 8000
```

Backend sobe em `http://localhost:8000`.
Health check: `http://localhost:8000/api/health`.

## 3. Rodar o frontend (Angular)

```bash
cd frontend
npm install
npm run dev
```

Abre em `http://localhost:4200`. Cole o caminho da pasta do
projeto que você quer analisar (o caminho é lido pelo backend, que
roda na sua máquina — por isso funciona com caminhos tipo
`C:\Users\Saullo\AndroidStudioProjects\App_ElaMais`).

## 4. Start Completo

```bash
Executar o start.bat
```

## Estrutura

```text
ai-project-analyzer/
├── backend/
│   ├── app/
│   │   ├── main.py                # rotas FastAPI
│   │   ├── agents/
│   │   │   └── project_analyzer.py    # orquestra scan + prompt + Ollama
│   │   ├── scanners/
│   │   │   ├── project_scanner.py     # varredura de diretório
│   │   │   ├── technology_detector.py # detecção determinística de tech
│   │   │   └── navigation_analyzer.py # heurística de telas/órfãs
│   │   ├── services/
│   │   │   └── ollama_client.py       # chamada HTTP ao Ollama local
│   │   └── models/
│   │       └── schemas.py
│   └── requirements.txt
├── frontend/                      # Angular standalone (v18)
│   └── src/app/...
└── reports/                       # relatórios .md gerados
```

## Por que ficou assim (decisões do MVP)

- **Nunca manda o projeto inteiro pra LLM.** Só estrutura resumida
  + trechos de arquivos de config + achados determinísticos. Isso é
  o que permite usar modelo pequeno em hardware modesto.
- **Detecção de tecnologia e telas órfãs são 100% determinísticas**
  (regras/regex), não dependem da LLM acertar. A LLM só interpreta
  e escreve o relatório em cima disso — reduz alucinação.
- **Sem banco de dados ainda.** Cada análise só salva um `.md` em
  `reports/`. Histórico e comparação de versões ficam pra próxima
  etapa (é o que o documento original chama de "Segunda versão").

## Próximos passos sugeridos (não incluídos neste MVP)

- Agente de Arquitetura mais robusto (hoje a arquitetura é inferida
  só pela LLM olhando a estrutura — funciona, mas é raso).
- Agente de Segurança (gitleaks + semgrep + trivy) — você já tem
  uma base pronta disso no seu projeto `radar-seguranca`, dá pra
  reaproveitar boa parte.
- Histórico de análises e comparação entre versões (SQLite).
- Suporte a múltiplos projetos cadastrados.
#
#
