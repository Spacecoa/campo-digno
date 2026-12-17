# Privacidade — Campo Digno (LGPD em linguagem simples)

## 1. Aviso de privacidade (pronto para colar no bot)

> Antes de ler seu documento, preciso da sua autorização: a carta pode conter
> dados sensíveis. Eu uso o documento SÓ para te explicar e apago a foto logo
> depois da leitura. Se concorda, responda: *SIM, AUTORIZO*. Depois envie o
> documento de novo. Responda *MEUS DADOS* para ver o que guardo ou *APAGAR*
> para apagar tudo.

## 2. Fluxo de consentimento explícito

```
pessoa envia foto/PDF
        │
        ▼
 tem consentimento no banco? ── não ──► pede "SIM, AUTORIZO" e DESCARTA a mídia
        │ sim                               (não é salva nem lida)
        ▼
 salva em arquivo temporário → lê (OCR) → explica → apaga o arquivo
        │
        ▼
 registra só: data, tipo de entrada, ação — número pseudonimizado (HMAC-SHA256)
```

## 3. Checklist LGPD de implantação

- [ ] Definir `AUDIT_HMAC_KEY` longa e secreta no `.env` (nunca no código)
- [ ] Verificar que as tabelas `eventos` e `consentimentos` existem (o núcleo cria sozinho)
- [ ] Garantir que logs do worker não gravam número, nome nem conteúdo de documento
- [ ] Testar MEUS DADOS e APAGAR com um número de teste antes do piloto
- [ ] Nomear o responsável (controlador) — geralmente o coletivo que opera
- [ ] Preencher o ROPA abaixo e guardar com o responsável

## 4. ROPA de uma página (modelo)

| Campo | Preenchimento |
|---|---|
| Controlador | [coletivo/sindicato que opera o robô] |
| Finalidade | Verificar elegibilidade a benefícios rurais e explicar cartas do INSS |
| Dados tratados | Número de WhatsApp (pseudonimizado por HMAC), metadados de atendimento; documentos apenas em memória/arquivo temporário, apagados após a leitura |
| Dados sensíveis | Possível citação de saúde em cartas do INSS — art. 11, II, "f" (tutela da saúde) e consentimento explícito |
| Base legal | Consentimento (art. 7º, I) para documentos; legítimo interesse (art. 7º, IX) para registros de auditoria |
| Compartilhamento | Nenhum. IA roda na máquina do operador; nada vai para nuvem estrangeira |
| Retenção | Registros de auditoria: até 30 dias; mídia: apagada após a leitura |
| Direitos do titular | MEUS DADOS (acesso) e APAGAR (eliminação) por comando no próprio WhatsApp — art. 18 |
| Segurança | HMAC-SHA256 para pseudonimização, acesso restrito ao servidor, webhook com token |
| Incidentes | Avisar ANPD e titulares em prazo razoável; registrar causa e correção |
