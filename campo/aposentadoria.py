"""Regras de aposentadoria rural e híbrida (verificado em dez/2026).

Fontes: Lei 8.213/91 (arts. 11, VII; 39; 48, §§ 2º-4º; 55, § 3º; 106);
EC 103/2019; Lei 13.846/2019 (autodeclaração); Tema 642 e Tema 1.007 do STJ;
Súmula 149 do STJ; Tema 327 da TNU. Salário mínimo 2026: R$ 1.621
(Decreto 12.797/2025) — atualizar todo janeiro.

Funções puras: orientação, não aconselhamento jurídico.
"""

SALARIO_MINIMO_2026 = 1621.00
MESOS_CARENCIA = 180  # 15 anos


def aposentadoria_rural(idade: int, sexo: str, meses_rurais: int,
                        atividade_rural_recente: bool) -> dict:
    """Segurado especial: 60 anos (H) / 55 (M) + 180 meses de atividade rural
    em regime de economia familiar. Valor: 1 salário mínimo.
    Exige atividade rural no período imediatamente anterior (Tema 642 STJ) ou
    qualidade de segurado mantida (até 12 meses após parar)."""
    s = sexo.strip().upper()
    idade_min = 55 if s in ("F", "MULHER") else 60
    falta_idade = max(0, idade_min - idade)
    falta_meses = max(0, MESOS_CARENCIA - meses_rurais)
    ok = falta_idade == 0 and falta_meses == 0 and atividade_rural_recente
    return {
        "tipo": "aposentadoria_rural",
        "elegivel": ok,
        "idade_minima": idade_min,
        "falta_idade_anos": falta_idade,
        "falta_atividade_meses": falta_meses,
        "precisa_atividade_recente": not atividade_rural_recente,
        "valor_estimado": SALARIO_MINIMO_2026 if ok else None,
        "fundamentos": ["Lei 8.213/91, arts. 39, I, e 48, § 2º",
                        "Tema 642 do STJ (atividade rural recente)"],
    }


def aposentadoria_hibrida(idade: int, sexo: str, meses_rurais: int,
                          meses_urbanos: int) -> dict:
    """Soma campo + cidade: 65 anos (H) / 62 (M) + 180 meses somados.
    Tempo rural remoto conta como carência (Tema 1.007 STJ).
    Valor: 60% da média + 2%/ano acima de 15 (M) ou 20 (H); piso 1 SM."""
    s = sexo.strip().upper()
    idade_min = 62 if s in ("F", "MULHER") else 65
    total = meses_rurais + meses_urbanos
    falta_idade = max(0, idade_min - idade)
    falta_meses = max(0, MESOS_CARENCIA - total)
    ok = falta_idade == 0 and falta_meses == 0
    return {
        "tipo": "aposentadoria_hibrida",
        "elegivel": ok,
        "idade_minima": idade_min,
        "falta_idade_anos": falta_idade,
        "falta_meses_somados": falta_meses,
        "meses_somados": total,
        "valor_estimado": f"no mínimo R$ {SALARIO_MINIMO_2026:,.2f}" if ok else None,
        "fundamentos": ["Lei 8.213/91, art. 48, § 3º",
                        "Tema 1.007 do STJ (tempo rural remoto conta)",
                        "EC 103/2019 (cálculo 60% + 2%/ano)"],
    }


def explicar(rural: dict, hibrida: dict) -> str:
    """Texto simples para WhatsApp."""
    partes = []
    if rural["elegivel"]:
        partes.append(
            "✅ *Aposentadoria rural*: pelos seus dados, você JÁ PODE pedir! "
            f"O valor é de 1 salário mínimo (R$ {SALARIO_MINIMO_2026:,.2f}).")
    else:
        faltas = []
        if rural["falta_idade_anos"]:
            faltas.append(f"faltam {rural['falta_idade_anos']} ano(s) de idade "
                          f"(mínimo: {rural['idade_minima']})")
        if rural["falta_atividade_meses"]:
            faltas.append(f"faltam {rural['falta_atividade_meses']} meses de "
                          "atividade rural comprovada")
        if rural["precisa_atividade_recente"]:
            faltas.append("é preciso estar trabalhando no campo (ou ter parado "
                          "há menos de 12 meses)")
        partes.append("❌ *Aposentadoria rural* ainda não fecha: " +
                      "; ".join(faltas) + ".")
    if hibrida["elegivel"]:
        partes.append(
            "✅ *Aposentadoria híbrida* (campo + cidade somados): pelos seus "
            "dados, você JÁ PODE pedir. O valor é de no mínimo 1 salário "
            "mínimo — pode ser mais, dependendo das contribuições da cidade.")
    else:
        faltas = []
        if hibrida["falta_idade_anos"]:
            faltas.append(f"faltam {hibrida['falta_idade_anos']} ano(s) de idade "
                          f"(mínimo: {hibrida['idade_minima']})")
        if hibrida["falta_meses_somados"]:
            faltas.append(f"faltam {hibrida['falta_meses_somados']} meses somando "
                          "campo e cidade")
        partes.append("❌ *Aposentadoria híbrida* ainda não fecha: " +
                      "; ".join(faltas) + ".")
    partes.append(
        "\n⚠️ O ponto que mais derruba pedido é a PROVA do tempo no campo. "
        "Responda *PROVAS* que eu mando a lista do que juntar.\n"
        "Isto é orientação, não aconselhamento jurídico. Para pedir: aplicativo "
        "Meu INSS ou ligue 135 (grátis).")
    return "\n\n".join(partes)
