"""Guia de provas do tempo rural e verificação do seguro-defeso.

Fontes (verificado em dez/2026): Lei 8.213/91, art. 55, § 3º (início de prova
material obrigatório) e art. 106; Súmula 149 do STJ (testemunha sozinha não
basta); Lei 13.846/2019 (autodeclaração + CNIS do segurado especial);
Tema 327 da TNU (documento em nome do cônjuge do grupo familiar vale).
Seguro-defeso: Lei 8.213/91, arts. 80 e 80-A; valor = 1 salário mínimo.

Funções puras: orientação, não aconselhamento jurídico.
"""

# Início de prova material: documentos da ÉPOCA, quanto mais antigos melhor.
PROVAS_RURAIS = [
    "Autodeclaração de segurado especial (peça no sindicato rural ou no Meu INSS)",
    "Notas fiscais de venda da produção (arroz, leite, milho...)",
    "Bloco de notas de produtor rural",
    "Contrato de arrendamento ou parceria da terra",
    "Certidão de casamento ou de nascimento dos filhos com a profissão 'lavrador'",
    "Cadastro no INCRA, CCIR ou ITR (documento da terra)",
    "Notas de compra de insumos (semente, adubo, ração)",
    "Registro em cooperativa ou sindicato de trabalhadores rurais",
    "Título de eleitor antigo com profissão rural",
    "Fotos antigas trabalhando na lavoura, com data",
    "Testemunhas que viram o trabalho (2 ou mais — elas COMPLEMENTAM os documentos, não substituem)",
]

PROVAS_DEFESO = [
    "Carteira de pescador (RGP) emitida e em dia",
    "Registro ou filiação na colônia de pescadores",
    "Comprovante de residência",
    "Nada de carteira assinada nem outro benefício do INSS (exceto pensão ou auxílio por morte)",
]


def guia_provas() -> str:
    linhas = ["📋 *Provas do tempo no campo* — junte o que tiver:"]
    linhas += [f"• {p}" for p in PROVAS_RURAIS]
    linhas.append(
        "\nRegras de ouro: documento DA ÉPOCA vale mais; testemunha sozinha não "
        "basta (Súmula 149 do STJ); documento em nome do marido/esposa ou de "
        "quem divide a lavoura com você também serve (Tema 327 da TNU).")
    return "\n".join(linhas)


def seguro_defeso(rgp_em_dia: bool, filiado_colonia: bool,
                  outro_vinculo: bool) -> dict:
    """Checagem simples do seguro-defeso do pescador artesanal.
    Valor: 1 salário mínimo por parcela, pago nos meses de defeso
    (período de proibição da pesca)."""
    ok = rgp_em_dia and filiado_colonia and not outro_vinculo
    faltas = []
    if not rgp_em_dia:
        faltas.append("carteira de pescador (RGP) em dia")
    if not filiado_colonia:
        faltas.append("registro na colônia de pescadores")
    if outro_vinculo:
        faltas.append("não pode ter carteira assinada nem outro benefício")
    return {"elegivel": ok, "faltas": faltas,
            "fundamentos": ["Lei 8.213/91, arts. 80 e 80-A"]}


def explicar_defeso(r: dict) -> str:
    if r["elegivel"]:
        return ("✅ Pelos seus dados, você PODE pedir o seguro-defeso: 1 salário "
                "mínimo por mês durante os meses de defeso. O pedido é no "
                "aplicativo Meu INSS ou pelo 135. Guarde a carteira de pescador "
                "e o comprovante da colônia — são sua prova.")
    return ("❌ Ainda falta: " + "; ".join(r["faltas"]) + ". Resolva isso na "
            "colônia de pescadores da sua região e tente de novo. "
            "Isto é orientação, não aconselhamento jurídico.")
