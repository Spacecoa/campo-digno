"""Orquestrador WhatsApp do Campo Digno (Eixo 6 — trabalhador rural).

Fluxos:
- "RURAL idade X, sexo M/F, meses Y [, urbano Z]" → elegibilidade rural+híbrida
  (calculado e esquecido — nada é guardado)
- "PROVAS" → guia de provas do tempo rural
- "DEFESO rgp sim/nao, colonia sim/nao, outro sim/nao" → checagem seguro-defeso
- Foto/PDF de carta do INSS → delega ao pipeline do Leia por Mim
  (mesmo motor, prompts rurais) — exige consentimento explícito
- Direitos do titular (LGPD, art. 18): MEUS DADOS e APAGAR

deps injetável para testes, mesmo padrão do ecossistema.
"""
import re

from colosso_core import whatsapp as core_whatsapp
from colosso_core import auditoria as core_auditoria

from campo import aposentadoria, provas

APP = "campo-digno"

SAUDACAO = (
    "Olá! Eu sou o Campo Digno, o robô de quem trabalha na roça, na pesca ou "
    "no assentamento. Posso:\n"
    "1️⃣ Ver se você já pode pedir a APOSENTADORIA RURAL — me mande: "
    "*rural idade 58, sexo M, meses 200* (se trabalhou na cidade, some: "
    "urbano 60)\n"
    "2️⃣ Mandar a lista de PROVAS do tempo de campo — responda *PROVAS*\n"
    "3️⃣ Verificar o SEGURO-DEFESO do pescador — responda *DEFESO rgp sim, "
    "colonia sim, outro nao*\n"
    "4️⃣ Ler carta do INSS — envie FOTO ou PDF\n\n"
    "Informação, não aconselhamento jurídico. "
    "Privacidade: *MEUS DADOS* mostra o que guardo, *APAGAR* apaga tudo."
)
PEDIDO_CONSENTIMENTO = (
    "Antes de ler seu documento, preciso da sua autorização: a carta pode "
    "conter dados sensíveis. Eu uso o documento SÓ para te explicar e apago a "
    "foto logo depois da leitura.\n\n"
    "Se concorda, responda: *SIM, AUTORIZO*. Depois envie o documento de novo."
)
RESPOSTA_CONSENTIMENTO = (
    "Obrigado! Autorização registrada. Agora pode enviar a foto ou PDF."
)

RE_RURAL = re.compile(
    r"rural\s+idade\s*(\d+).*?sexo\s*([MFmf]).*?meses\s*(\d+)"
    r"(?:.*?urbano\s*(\d+))?",
    re.IGNORECASE | re.DOTALL)
RE_DEFESO = re.compile(
    r"defeso\s+rgp\s*(sim|n[aã]o).*?colonia\s*(sim|n[aã]o).*?outro\s*(sim|n[aã]o)",
    re.IGNORECASE | re.DOTALL)


def _sim(t: str) -> bool:
    return t.strip().lower().startswith("s")


# --- Privacidade: padrões injetáveis (fail-closed sem banco) -----------------

def _tem_consentimento_padrao(numero: str) -> bool:
    try:
        return core_auditoria.tem_consentimento(APP, numero)
    except Exception:
        return False


def _consentir_padrao(numero: str) -> bool:
    try:
        return core_auditoria.consentir(APP, numero)
    except Exception:
        return False


def _consultar_padrao(numero: str) -> list[dict]:
    try:
        return core_auditoria.consultar_titular(APP, numero)
    except Exception:
        return []


def _apagar_padrao(numero: str) -> int:
    try:
        return core_auditoria.apagar_titular(APP, numero)
    except Exception:
        return 0


async def processar_mensagem(evento: dict, deps: dict | None = None) -> dict | None:
    deps = deps or {}
    enviar = deps.get("enviar",
                      lambda n, t: core_whatsapp.enviar_texto(n, t, instancia=APP))
    tem_consentimento = deps.get("tem_consentimento", _tem_consentimento_padrao)
    consentir = deps.get("consentir", _consentir_padrao)
    consultar_dados = deps.get("consultar_dados", _consultar_padrao)
    apagar_dados = deps.get("apagar_dados", _apagar_padrao)

    msg = core_whatsapp.extrair_mensagem(evento)
    if not msg or not msg["numero"]:
        return None

    texto = (msg["texto"] or "").strip()
    t = texto.upper()

    # --- Direitos do titular e consentimento ---
    if "MEUS DADOS" in t:
        dados = consultar_dados(msg["numero"])
        if not dados:
            enviar(msg["numero"],
                   "Não encontrei nenhum registro seu. As verificações que você "
                   "faz aqui não ficam guardadas: são calculadas e esquecidas.")
        else:
            enviar(msg["numero"],
                   f"Encontrei {len(dados)} registro(s) de atendimento, sem seu "
                   "nome nem telefone em claro. Para apagar tudo, responda *APAGAR*.")
        return {"acao": "consulta_dados"}
    if t.startswith("APAGAR"):
        n = apagar_dados(msg["numero"])
        enviar(msg["numero"],
               f"Pronto! Apaguei {n} registro(s) e sua autorização. "
               "Se quiser usar de novo, é só recomeçar.")
        return {"acao": "dados_apagados", "registros_apagados": n}
    if "AUTORIZO" in t or t == "SIM":
        if consentir(msg["numero"]):
            enviar(msg["numero"], RESPOSTA_CONSENTIMENTO)
            return {"acao": "consentimento_dado"}
        enviar(msg["numero"], "Estou em manutenção e não consegui registrar sua "
                              "autorização. Tente de novo em alguns minutos.")
        return {"acao": "consentimento_falhou"}

    # --- Fluxo 1: elegibilidade rural + híbrida (nada é guardado) ---
    m = RE_RURAL.search(texto)
    if m:
        idade, sexo, meses = int(m.group(1)), m.group(2), int(m.group(3))
        urbano = int(m.group(4)) if m.group(4) else 0
        rural = aposentadoria.aposentadoria_rural(idade, sexo, meses,
                                                  atividade_rural_recente=True)
        hibrida = aposentadoria.aposentadoria_hibrida(idade, sexo, meses, urbano)
        enviar(msg["numero"], aposentadoria.explicar(rural, hibrida))
        return {"acao": "elegibilidade", "rural": rural["elegivel"],
                "hibrida": hibrida["elegivel"]}

    # --- Fluxo 2: guia de provas ---
    if t.startswith("PROVAS"):
        enviar(msg["numero"], provas.guia_provas())
        return {"acao": "guia_provas"}

    # --- Fluxo 3: seguro-defeso ---
    m = RE_DEFESO.search(texto)
    if m:
        r = provas.seguro_defeso(_sim(m.group(1)), _sim(m.group(2)),
                                 _sim(m.group(3)))
        enviar(msg["numero"], provas.explicar_defeso(r))
        return {"acao": "defeso", "elegivel": r["elegivel"]}

    # --- Fluxo 4: documento (carta do INSS) — exige consentimento ---
    if msg["imagem_b64"] or msg["pdf_b64"]:
        if not tem_consentimento(msg["numero"]):
            enviar(msg["numero"], PEDIDO_CONSENTIMENTO)
            return {"acao": "consentimento_pendente"}  # mídia descartada
        enviar(msg["numero"], "Recebi seu documento! Estou lendo e já respondo "
                              "com a explicação em linguagem simples.")
        return {"acao": "documento_recebido"}

    enviar(msg["numero"], SAUDACAO)
    return {"acao": "saudacao"}
