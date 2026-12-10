# Fluxo de Atendimento

Árvore de decisão completa do Rebô. Cada ramo corresponde a um módulo em [`prompt/modulos/`](../prompt/modulos/).

## Menu principal

| Opção | Tema | Módulo |
|-------|------|--------|
| 1 | Mestrado MUST | [10-mestrado-must.md](../prompt/modulos/10-mestrado-must.md) |
| 2 | Doutorado FICS | [20-doutorado-fics.md](../prompt/modulos/20-doutorado-fics.md) |
| 3 | Outros Cursos & Faculdades | [30-outros-cursos.md](../prompt/modulos/30-outros-cursos.md) |
| 4 | Revisão de Textos | [40-revisao-de-textos.md](../prompt/modulos/40-revisao-de-textos.md) |
| 5 | Outra Demanda | [50-outras-demandas.md](../prompt/modulos/50-outras-demandas.md) |

## Submenus

### 1 — Mestrado MUST

| Código | Fluxo | Ação |
|--------|-------|------|
| 1A | Orçamento WebQuest/Fóruns | Valores, instruções e Pix. `SIM` → orientações dos papers; `CONTRATAR` → coleta de dados (retorno em até 2h) |
| 1B | Orçamento Dissertação | Envia link do Drive. `CONTRATAR` → coleta de dados |
| 1C | Comunicar pagamento | Envia link do Google Forms |
| 1D | Assessoria de revalidação de diploma | Valores. `CONTRATAR` → coleta de dados |
| 1E | Falar com atendente | Solicita nome completo e instituição |

### 2 — Doutorado FICS

| Código | Fluxo | Ação |
|--------|-------|------|
| 2A | Acompanhamento mensal (R$ 425/mês) | `CONTRATAR` → coleta de dados |
| 2B | Orçamento tese | Solicita descrição da demanda |
| 2C | Falar com atendente | Coleta de dados |

### 3, 4 e 5

- **3 — Outros cursos:** coleta necessidade, nome e instituição; equipe acionada.
- **4 — Revisão de textos:** envia link do Drive com valores; `CONTRATAR` → coleta de dados.
- **5 — Outras demandas:** coleta descrição, nome e instituição; aceita avaliação de 0 a 10.

## Palavras-chave especiais

Funcionam em qualquer ponto da conversa (ver [90-casos-especiais.md](../prompt/modulos/90-casos-especiais.md)):

| Gatilho | Resposta |
|---------|----------|
| `MENU` | Reexibe o menu principal |
| `desformatação` | Explica causas de perda de formatação e entrega de arquivos (Word editável, não editável e PDF) |
| `preciso de ajuda` / `já sou cliente` | Coleta descrição, nome e instituição |

## SLA

Todo encaminhamento para a equipe humana informa retorno **em até 2h (seg–sex, 08h30 às 19h)**.
