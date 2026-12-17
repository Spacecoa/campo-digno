# Campo Digno

![Licença: AGPL-3.0](https://img.shields.io/badge/licen%C3%A7a-AGPL--3.0-blue)
![Python](https://img.shields.io/badge/python-3.11%2B-green)

> 🧭 **Ecossistema COLOSSO** — eixo 6 (expansão rural)
> [Core](https://github.com/Spacecoa/colosso-core) › [Leia por Mim](https://github.com/Spacecoa/leia-por-mim) › [Radar Municipal](https://github.com/Spacecoa/radar-municipal) › [Trabalho Justo](https://github.com/Spacecoa/trabalho-justo) › **Campo Digno**

**O que é:** um robô de WhatsApp para quem trabalha na roça, na pesca artesanal
ou no assentamento. Ele responde as três perguntas que mais tiram o sono do
trabalhador rural:

1. **"Já posso me aposentar?"** — verifica a aposentadoria rural (60 anos
   homem / 55 mulher + 15 anos de campo) E a híbrida (65/62 anos somando
   campo + cidade) ao mesmo tempo, com os artigos da lei citados.
2. **"Como eu provo que trabalhei na roça?"** — manda a lista de provas que o
   INSS aceita, na ordem do que vale mais (documento da época primeiro;
   testemunha sozinha não basta — Súmula 149 do STJ).
3. **"Tenho direito ao seguro-defeso?"** — checagem simples para o pescador
   artesanal: carteira de pescador em dia, colônia, sem outro vínculo.

E, como o irmão mais velho (Leia por Mim), também **lê cartas do INSS** por
foto ou PDF — com a mesma proteção de privacidade.

**Para quem é:** sindicatos de trabalhadores rurais, colônias de pescadores,
assentamentos, comunidades quilombolas, movimentos de agricultura familiar.
Código aberto (AGPL-3.0).

## Como usar pelo WhatsApp (depois de instalado)

- Manda: `rural idade 58, sexo M, meses 200, urbano 60` → verifica rural + híbrida
- Manda: `PROVAS` → lista do que juntar para provar o tempo de campo
- Manda: `DEFESO rgp sim, colonia sim, outro nao` → checa o seguro-defeso
- Manda foto da carta do INSS → pede autorização (**SIM, AUTORIZO**) → explica
- **MEUS DADOS** mostra o que é guardado · **APAGAR** apaga tudo

## Como colocar para funcionar

```bash
git clone https://github.com/Spacecoa/campo-digno.git
cd campo-digno
pip install -r requirements.txt

# Testar (não precisa de nada rodando)
python tests/test_campo.py
```

Usa o núcleo compartilhado (github.com/Spacecoa/colosso-core) e, para a
leitura de cartas, o mesmo pipeline do Leia por Mim (OCR + RAG sobre a Lei
8.213/91, que já contém os artigos rurais). Para o WhatsApp, Evolution API —
instância "campo-digno".

## Limites honestos

- As verificações **não ficam guardadas** — são calculadas e esquecidas;
  documentos só são lidos **depois da sua autorização** e a foto é apagada em
  seguida. Comandos de privacidade: **MEUS DADOS** e **APAGAR**
  (detalhes em [docs/PRIVACIDADE.md](docs/PRIVACIDADE.md))
- O robô diz se os requisitos fecham — quem concede o benefício é o INSS.
  Para pedir: aplicativo Meu INSS ou ligue 135 (grátis)
- O salário mínimo de referência (R$ 1.621 em 2026) está em
  `campo/aposentadoria.py` — atualize todo janeiro
- Regras verificadas em dezembro de 2026: Lei 8.213/91 (arts. 39, 48, 55, 80),
  EC 103/2019, Lei 13.846/2019, Temas 642 e 1.007 do STJ, Súmula 149 do STJ,
  Tema 327 da TNU
- O robô sempre repete: informação, não aconselhamento jurídico

Projeto do ecossistema COLOSSO. Núcleo compartilhado: github.com/Spacecoa/colosso-core
Site do projeto: github.com/Spacecoa/colosso-site
