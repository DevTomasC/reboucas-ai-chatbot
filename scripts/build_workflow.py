"""Gera workflows/rebo-whatsapp-agent.json a partir de prompt/build/prompt_final.txt.

Uso:  py scripts/build_workflow.py

- Placeholders {{NOME}} do prompt viram expressões n8n `{{ $env.NOME }}`,
  de modo que nenhum link, chave ou dado sensível fica no repositório.
- O build falha se algum placeholder não estiver declarado em .env.example.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROMPT_FILE = ROOT / "prompt/build/prompt_final.txt"
ENV_EXAMPLE = ROOT / ".env.example"
OUTPUT_FILE = ROOT / "workflows/rebo-whatsapp-agent.json"
PLACEHOLDER = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")


def load_prompt() -> str:
    text = PROMPT_FILE.read_text(encoding="utf-8").replace("\r\n", "\n")
    declared = set(re.findall(r"^([A-Z][A-Z0-9_]*)=", ENV_EXAMPLE.read_text(encoding="utf-8"), re.M))
    missing = sorted(set(PLACEHOLDER.findall(text)) - declared)
    if missing:
        sys.exit(f"Placeholders sem declaração em .env.example: {', '.join(missing)}")
    return "=" + PLACEHOLDER.sub(r"{{ $env.\1 }}", text)


prompt = load_prompt()
HDR_EVO = {"parameters": [{"name": "apikey", "value": "={{ $env.EVOLUTION_API_KEY }}"}]}


def node(id_, name, type_, ver, pos, params, **extra):
    return {"id": id_, "name": name, "type": type_, "typeVersion": ver,
            "position": pos, "parameters": params, **extra}

nodes = [
    node("n1", "Webhook Evolution", "n8n-nodes-base.webhook", 2, [0, 300], {
        "httpMethod": "POST", "path": "rebo-whatsapp", "options": {}},
        webhookId="rebo-whatsapp"),
    node("n2", "Ignorar grupos e mensagens próprias", "n8n-nodes-base.if", 2.2, [220, 300], {
        "conditions": {
            "options": {"caseSensitive": True, "typeValidation": "loose"},
            "combinator": "and",
            "conditions": [
                {"id": "c1", "operator": {"type": "boolean", "operation": "false"},
                 "leftValue": "={{ $json.body.data.key.fromMe }}", "rightValue": ""},
                {"id": "c2", "operator": {"type": "string", "operation": "endsWith"},
                 "leftValue": "={{ $json.body.data.key.remoteJid }}", "rightValue": "@s.whatsapp.net"},
            ]}}),
    node("n3", "Normalizar dados", "n8n-nodes-base.set", 3.4, [440, 300], {
        "assignments": {"assignments": [
            {"id": "a1", "name": "instance", "type": "string", "value": "={{ $json.body.instance }}"},
            {"id": "a2", "name": "remoteJid", "type": "string", "value": "={{ $json.body.data.key.remoteJid }}"},
            {"id": "a3", "name": "messageId", "type": "string", "value": "={{ $json.body.data.key.id }}"},
            {"id": "a4", "name": "pushName", "type": "string", "value": "={{ $json.body.data.pushName }}"},
            {"id": "a5", "name": "messageType", "type": "string", "value": "={{ $json.body.data.messageType }}"},
            {"id": "a6", "name": "text", "type": "string",
             "value": "={{ $json.body.data.message.conversation || $json.body.data.message.extendedTextMessage?.text || '' }}"},
        ]}, "options": {}}),
    node("n4", "Tipo de mensagem", "n8n-nodes-base.switch", 3.2, [660, 300], {
        "rules": {"values": [
            {"conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"}, "combinator": "and",
                "conditions": [{"id": "s1", "operator": {"type": "string", "operation": "equals"},
                                "leftValue": "={{ $json.messageType }}", "rightValue": "audioMessage"}]},
             "renameOutput": True, "outputKey": "Áudio"},
            {"conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"}, "combinator": "and",
                "conditions": [{"id": "s2", "operator": {"type": "string", "operation": "notEmpty"},
                                "leftValue": "={{ $json.text }}", "rightValue": ""}]},
             "renameOutput": True, "outputKey": "Texto"},
        ]}, "options": {}}),
    node("n5", "Baixar áudio (Evolution)", "n8n-nodes-base.httpRequest", 4.2, [900, 140], {
        "method": "POST",
        "url": "={{ $env.EVOLUTION_API_URL }}/chat/getBase64FromMediaMessage/{{ $json.instance }}",
        "sendHeaders": True, "headerParameters": HDR_EVO,
        "sendBody": True, "specifyBody": "json",
        "jsonBody": "={{ JSON.stringify({ message: { key: { id: $json.messageId } }, convertToMp4: false }) }}",
        "options": {}}),
    node("n6", "Base64 para arquivo", "n8n-nodes-base.convertToFile", 1.1, [1120, 140], {
        "operation": "toBinary", "sourceProperty": "base64",
        "options": {"fileName": "audio.ogg", "mimeType": "audio/ogg"}}),
    node("n7", "Transcrever (Groq Whisper)", "n8n-nodes-base.httpRequest", 4.2, [1340, 140], {
        "method": "POST", "url": "https://api.groq.com/openai/v1/audio/transcriptions",
        "sendHeaders": True,
        "headerParameters": {"parameters": [{"name": "Authorization", "value": "=Bearer {{ $env.GROQ_API_KEY }}"}]},
        "sendBody": True, "contentType": "multipart-form-data",
        "bodyParameters": {"parameters": [
            {"parameterType": "formBinaryData", "name": "file", "inputDataFieldName": "data"},
            {"name": "model", "value": "whisper-large-v3"},
            {"name": "language", "value": "pt"},
        ]}, "options": {}}),
    node("n8", "Texto do áudio", "n8n-nodes-base.set", 3.4, [1560, 140], {
        "assignments": {"assignments": [
            {"id": "b1", "name": "text", "type": "string", "value": "={{ $json.text }}"},
            {"id": "b2", "name": "remoteJid", "type": "string", "value": "={{ $('Normalizar dados').item.json.remoteJid }}"},
            {"id": "b3", "name": "instance", "type": "string", "value": "={{ $('Normalizar dados').item.json.instance }}"},
        ]}, "options": {}}),
    node("n9", "Agente Rebô", "@n8n/n8n-nodes-langchain.agent", 1.7, [1800, 300], {
        "promptType": "define",
        "text": "={{ $json.text }}",
        "options": {"systemMessage": prompt}}),
    node("n10", "Gemini 2.5 Flash", "@n8n/n8n-nodes-langchain.lmChatGoogleGemini", 1, [1700, 540], {
        "modelName": "models/gemini-2.5-flash", "options": {"temperature": 0.3}},
        credentials={"googlePalmApi": {"id": "CONFIGURAR", "name": "Google Gemini (PaLM) API"}}),
    node("n11", "Memória da conversa", "@n8n/n8n-nodes-langchain.memoryBufferWindow", 1.3, [1900, 540], {
        "sessionIdType": "customKey", "sessionKey": "={{ $json.remoteJid }}", "contextWindowLength": 20}),
    node("n12", "Enviar resposta (Evolution)", "n8n-nodes-base.httpRequest", 4.2, [2160, 300], {
        "method": "POST",
        "url": "={{ $env.EVOLUTION_API_URL }}/message/sendText/{{ $('Normalizar dados').item.json.instance }}",
        "sendHeaders": True, "headerParameters": HDR_EVO,
        "sendBody": True, "specifyBody": "json",
        "jsonBody": "={{ JSON.stringify({ number: $('Normalizar dados').item.json.remoteJid.split('@')[0], text: $json.output, delay: 1200 }) }}",
        "options": {}}),
    node("n13", "Nota", "n8n-nodes-base.stickyNote", 1, [0, 0], {
        "width": 620, "height": 220,
        "content": "## Rebô – Agente WhatsApp\nVariáveis de ambiente: `EVOLUTION_API_URL`, `EVOLUTION_API_KEY`, `GROQ_API_KEY`.\nConfigure a credencial *Google Gemini (PaLM) API* no nó Gemini.\nNa Evolution API, aponte o webhook (evento `MESSAGES_UPSERT`) para a URL deste Webhook."}),
]

def link(*targets):
    return [{"node": t, "type": "main", "index": 0} for t in targets]

connections = {
    "Webhook Evolution": {"main": [link("Ignorar grupos e mensagens próprias")]},
    "Ignorar grupos e mensagens próprias": {"main": [link("Normalizar dados")]},
    "Normalizar dados": {"main": [link("Tipo de mensagem")]},
    "Tipo de mensagem": {"main": [link("Baixar áudio (Evolution)"), link("Agente Rebô")]},
    "Baixar áudio (Evolution)": {"main": [link("Base64 para arquivo")]},
    "Base64 para arquivo": {"main": [link("Transcrever (Groq Whisper)")]},
    "Transcrever (Groq Whisper)": {"main": [link("Texto do áudio")]},
    "Texto do áudio": {"main": [link("Agente Rebô")]},
    "Agente Rebô": {"main": [link("Enviar resposta (Evolution)")]},
    "Gemini 2.5 Flash": {"ai_languageModel": [[{"node": "Agente Rebô", "type": "ai_languageModel", "index": 0}]]},
    "Memória da conversa": {"ai_memory": [[{"node": "Agente Rebô", "type": "ai_memory", "index": 0}]]},
}

def main() -> None:
    workflow = {"name": "Rebô - Atendimento WhatsApp", "nodes": nodes, "connections": connections,
                "settings": {"executionOrder": "v1"}, "active": False}
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(workflow, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK: {OUTPUT_FILE.relative_to(ROOT)} ({len(nodes)} nós)")


if __name__ == "__main__":
    main()
