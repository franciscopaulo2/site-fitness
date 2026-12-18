"""Fórmulas de saúde: IMC, peso ideal e % de gordura (Deurenberg)."""


def calcular_imc(peso, altura):
    return round(peso / (altura ** 2), 2)


def classificar_imc(imc):
    """Classificação simplificada da OMS."""
    if imc < 18.5:
        return "Magreza"
    if imc < 25:
        return "Normal"
    if imc < 30:
        return "Sobrepeso"
    return "Obesidade"


def peso_ideal(altura):
    """Faixa de peso para IMC entre 18,5 e 24,9."""
    return round(18.5 * altura ** 2, 1), round(24.9 * altura ** 2, 1)


def percentual_gordura(imc, idade, sexo):
    """Deurenberg: 1,20*IMC + 0,23*idade - 10,8*sexo - 5,4 (sexo: 1 homem, 0 mulher)."""
    return round(1.20 * imc + 0.23 * idade - 10.8 * sexo - 5.4, 1)


def classificar_gordura(pct, sexo):
    faixas = (
        [(6, "Essencial"), (14, "Atlético"), (18, "Fitness"), (25, "Aceitável")]
        if sexo == 1
        else [(14, "Essencial"), (21, "Atlético"), (25, "Fitness"), (32, "Aceitável")]
    )
    for limite, nome in faixas:
        if pct < limite:
            return nome
    return "Obesidade"


def analisar(peso, altura, idade, sexo):
    imc = calcular_imc(peso, altura)
    gordura = percentual_gordura(imc, idade, sexo)
    return {
        "imc": imc,
        "classificacao_imc": classificar_imc(imc),
        "peso_ideal": peso_ideal(altura),
        "percentual_gordura": gordura,
        "classificacao_gordura": classificar_gordura(gordura, sexo),
    }
