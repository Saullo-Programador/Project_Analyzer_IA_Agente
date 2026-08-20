# AI Project Analyzer — Frontend (Next.js)

Reconstrução do frontend original (Angular) em Next.js 14 (App Router) + TypeScript,
já preparada para consumir o novo campo `security` retornado pelo backend
(Agente de Segurança).

## Rodando

```bash
npm install
cp .env.local.example .env.local   # ajuste NEXT_PUBLIC_API_BASE se necessário
npm run dev
```

Abre em `http://localhost:3000`. Por padrão espera o backend em
`http://localhost:8000/api` (mesmo backend FastAPI do projeto original —
lembre de atualizar o CORS do backend para liberar `http://localhost:3000`,
já que o Angular usava `4200`).

## Estrutura

- `app/page.tsx` — página única, com formulário de análise, status do Ollama,
  estatísticas e o relatório (abas "Relatório" / "Segurança").
- `components/` — `StatusBar`, `AnalyzeForm`, `StatsGrid`, `ReportTabs`,
  `SecurityFindings`.
- `lib/api.ts` — client HTTP (equivalente ao `analyzer.service.ts` do Angular).
- `lib/types.ts` — tipos equivalentes ao `AnalyzeResponse`/`HealthResponse`,
  incluindo `SecuritySummary` e `SecurityFinding`.
