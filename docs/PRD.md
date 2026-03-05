# PRD BPMA App (Resumo Derivado)

## Fonte
- `docs/sources/bpma_app_prd.pdf`
- Anexos operacionais (ANEXO 1, 2, 3, 3.1, 3.2, 4, 7)

## Objetivo do Produto
Digitalizar os controles de Boas Práticas de Manipulação de Alimentos (BPMA) em hotel/restaurante, substituindo papel e planilhas por registros auditáveis com alertas e rastreabilidade.

## Perfis de Usuário
- `operator`: registra controles e checklists
- `supervisor`: valida registros e trata não conformidades
- `quality`: responsável técnico/nutricionista
- `admin`: gestão de usuários, templates e parâmetros

## Módulos do MVP
- Autenticação e autorização por perfil (RBAC)
- Execução de checklists/templates digitais
- Registros sanitários (recebimento, temperatura, óleo, buffet, limpeza, hortifruti)
- Gestão de não conformidades (NC)
- Dashboard operacional com pendências, alertas e atrasos

## Fluxo Operacional
1. Usuário faz login
2. Seleciona setor/área
3. Visualiza pendências do dia
4. Executa template
5. Sistema valida faixas/regras
6. Em não conformidade: exige ação corretiva e abre NC (quando aplicável)
7. Supervisor/qualidade acompanha e encerra NCs

## Requisitos Funcionais-Chave
- Registro digital dos 7 templates BPMA
- Upload de evidência (foto/arquivo) por execução e NC
- Abertura automática de NC para temperatura fora de faixa
- Alertas no dashboard para NC aberta e tarefa crítica atrasada

## Estrutura de Dados Base (PRD + Anexos)
- `users`, `roles`
- `sectors`
- `templates`, `template_fields`
- `runs`, `run_items`
- `attachments`
- `nonconformities`
- `equipments`, `equipment_temperature_logs`
- `buffet_temperature_logs`
- `receiving_logs`
- `cleaning_logs` (limpeza diária/semanal unificada por template+run)

## Regras Sanitárias Identificadas
- Freezer: ideal até `-18°C`
- Refrigerados: ideal até `4°C`
- Faixa aceitável frio: `5°C` a `8°C` (com ação e rechecagem)
- Equipamentos quentes: ideal acima de `80°C`
- Óleo de fritura: máximo `180°C`, fita a cada `3 dias`
- Buffet quente: acima de `60°C` (até `6h`)
- Buffet frio: até `10°C` (até `4h`), entre `10°C` e `21°C` (até `2h`)

## Fora de Escopo do MVP
- Biblioteca documental completa
- Assistente IA/RAG
- Analytics avançado

## Observações
- Onde a fonte não explicita limites de forma inequívoca, o sistema manterá `TODO` parametrizável em `docs/Regras_BPMA.yml` e validação conservadora no backend.
