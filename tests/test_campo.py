"""Testes do Campo Digno: regras puras + orquestrador (tudo mockado).

Uso: python tests/test_campo.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, "/mnt/agents/output/colosso-core")  # dev local; em produção, pip install

from campo import aposentadoria, provas
from campo.orquestrador import processar_mensagem

PNG_B64 = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJ"
           "AAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")


def evento(texto=None, imagem=False):
    msg = {}
    if texto:
        msg["conversation"] = texto
    if imagem:
        msg["imageMessage"] = {"base64": PNG_B64}
    return {"event": "messages.upsert",
            "data": {"key": {"remoteJid": "5511@s.whatsapp.net", "fromMe": False},
                     "message": msg}}


def teste_aposentadoria_rural():
    r = aposentadoria.aposentadoria_rural(60, "H", 180, True)
    assert r["elegivel"] and r["valor_estimado"] == 1621.00
    r = aposentadoria.aposentadoria_rural(54, "F", 180, True)
    assert not r["elegivel"] and r["falta_idade_anos"] == 1  # mulher: 55
    r = aposentadoria.aposentadoria_rural(60, "H", 180, False)
    assert not r["elegivel"] and r["precisa_atividade_recente"]  # Tema 642 STJ
    print("OK  aposentadoria rural: idade, carência e atividade recente")


def teste_aposentadoria_hibrida():
    r = aposentadoria.aposentadoria_hibrida(65, "H", 120, 60)
    assert r["elegivel"] and r["meses_somados"] == 180
    r = aposentadoria.aposentadoria_hibrida(60, "F", 120, 60)
    assert not r["elegivel"] and r["falta_idade_anos"] == 2  # mulher híbrida: 62
    print("OK  aposentadoria híbrida: soma campo+cidade, idade 62/65")


def teste_defeso():
    r = provas.seguro_defeso(True, True, False)
    assert r["elegivel"]
    r = provas.seguro_defeso(False, True, False)
    assert not r["elegivel"] and any("RGP" in f for f in r["faltas"])
    print("OK  seguro-defeso: requisitos RGP, colônia e sem outro vínculo")


def teste_bot_elegibilidade():
    enviadas = []
    r = asyncio.run(processar_mensagem(
        evento("rural idade 58, sexo M, meses 200, urbano 60"),
        {"enviar": lambda n, t: enviadas.append(t)}))
    assert r["acao"] == "elegibilidade"
    assert "Aposentadoria rural" in enviadas[0] and "híbrida" in enviadas[0]
    assert "PROVAS" in enviadas[0]  # sempre aponta para o guia de provas
    print("OK  orquestrador: elegibilidade rural+híbrida com guia de provas")


def teste_bot_provas_e_defeso():
    enviadas = []
    r = asyncio.run(processar_mensagem(evento("PROVAS"),
                                       {"enviar": lambda n, t: enviadas.append(t)}))
    assert r["acao"] == "guia_provas" and "Súmula 149" in enviadas[0]
    r = asyncio.run(processar_mensagem(
        evento("defeso rgp sim, colonia sim, outro nao"),
        {"enviar": lambda n, t: enviadas.append(t)}))
    assert r["acao"] == "defeso" and r["elegivel"]
    print("OK  orquestrador: guia de provas e defeso")


def teste_bot_privacidade():
    enviadas = []
    # sem consentimento: documento descartado
    r = asyncio.run(processar_mensagem(
        evento(imagem=True),
        {"enviar": lambda n, t: enviadas.append(t),
         "tem_consentimento": lambda n: False}))
    assert r["acao"] == "consentimento_pendente" and "AUTORIZO" in enviadas[0]
    deps = {"enviar": lambda n, t: enviadas.append(t),
            "consentir": lambda n: True,
            "consultar_dados": lambda n: [],
            "apagar_dados": lambda n: 0}
    r = asyncio.run(processar_mensagem(evento("SIM, AUTORIZO"), deps))
    assert r["acao"] == "consentimento_dado"
    r = asyncio.run(processar_mensagem(evento("MEUS DADOS"), deps))
    assert r["acao"] == "consulta_dados"
    r = asyncio.run(processar_mensagem(evento("APAGAR"), deps))
    assert r["acao"] == "dados_apagados"
    print("OK  orquestrador: consentimento, MEUS DADOS e APAGAR (art. 18)")


if __name__ == "__main__":
    teste_aposentadoria_rural()
    teste_aposentadoria_hibrida()
    teste_defeso()
    teste_bot_elegibilidade()
    teste_bot_provas_e_defeso()
    teste_bot_privacidade()
    print("\nTodos os testes do Campo Digno passaram.")
