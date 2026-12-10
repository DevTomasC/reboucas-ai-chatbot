# Rebô — Assistente Virtual de WhatsApp com IA

Agente de atendimento inicial da **Rebouças Consultoria Acadêmica**. Faz a triagem de clientes via WhatsApp, apresenta valores e orçamentos, coleta dados e encaminha a equipe humana quando necessário.

![Workflow n8n](docs/assets/workflow-n8n.png)

## Funcionalidades

- **Triagem por menu hierárquico** — 5 opções principais com submenus (1A–1E, 2A–2C).
- **Orçamentos automáticos** — valores, taxas de urgência e instruções de pagamento via Pix.
- **Coleta padronizada de dados** — nome, instituição e descrição da demanda.
- **Palavras-chave especiais** — `MENU`, `SIM`, `CONTRATAR`, `desformatação`, `preciso de ajuda`.
- **Escalonamento humano** — retorno em até 2h (seg–sex, 08h30–19h).
- **Áudio** — transcrição de mensagens de voz.

## Arquitetura

```
WhatsApp ⇄ Evolution API ⇄ n8n ⇄ Google Gemini 2.5 Flash
                            ├── Groq (transcrição de áudio)
                            ├── Google Drive (orçamentos)
                            └── Google Forms (comunicação de pagamento)
```

O prompt é **modular**: cada mensagem/fluxo vive em um arquivo próprio em [`prompt/modulos/`](prompt/modulos/) e é consolidado em [`prompt/build/prompt_final.txt`](prompt/build/prompt_final.txt), o que facilita manutenção e reuso sem quebrar os demais fluxos.

## Stack

| Componente              | Uso                                   |
| ----------------------- | ------------------------------------- |
| n8n                     | Orquestração e automação              |
| Evolution API           | Integração com WhatsApp (não oficial) |
| Google Gemini 2.5 Flash | Modelo de linguagem                   |
| Groq                    | Processamento de áudio                |
| Google Drive / Forms    | Documentos e coleta de pagamentos     |

## Estrutura do repositório

```
.
├── docs/
│   ├── assets/workflow-n8n.png   # Captura do workflow
│   ├── visao-geral.md            # Visão geral e benefícios
│   └── fluxo-atendimento.md      # Árvore de decisão completa
├── prompt/
│   ├── modulos/                  # Fonte: um arquivo por fluxo
│   └── build/prompt_final.txt    # Prompt consolidado usado no agente
├── workflows/
│   └── rebo-whatsapp-agent.json  # Workflow n8n (importar)
├── scripts/build_workflow.py     # Regera o workflow a partir do prompt final
├── LICENSE.md
└── README.md
```

## Como atualizar o prompt

1. Edite o módulo correspondente em `prompt/modulos/`.
2. Reflita a mudança em `prompt/build/prompt_final.txt` (concatenação dos módulos na ordem numérica).
3. Rode `py scripts/build_workflow.py` para regenerar o workflow com o prompt atualizado e reimporte no n8n.

## Instalação

1. No n8n: **Workflows → Import from File** → `workflows/rebo-whatsapp-agent.json`.
2. Defina as variáveis de ambiente listadas em [`.env.example`](.env.example) (chaves de API, chave Pix e links de orçamento/formulário).
3. Crie a credencial _Google Gemini (PaLM) API_ e associe ao nó **Gemini 2.5 Flash**.
4. Na Evolution API, configure o webhook (evento `MESSAGES_UPSERT`) para a URL do nó **Webhook Evolution** (`/webhook/rebo-whatsapp`).
5. Ative o workflow.

> Nenhum dado sensível é versionado: chaves de API, chave Pix e links de documentos são lidos de variáveis de ambiente (`{{VARIAVEL}}` no prompt vira `{{ $env.VARIAVEL }}` no workflow). Nunca versione credenciais.

## Documentação

- [Visão geral](docs/visao-geral.md)
- [Fluxo de atendimento](docs/fluxo-atendimento.md)

## Licença

Uso não comercial com atribuição. Veja [LICENSE.md](LICENSE.md). Para uso comercial, entre em contato com o autor.

**Autor:** Tomas Correa
