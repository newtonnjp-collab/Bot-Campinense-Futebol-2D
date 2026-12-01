import bot


def test_limitar_valor_dentro_do_intervalo():
    assert bot.limitar(50, 0, 100) == 50


def test_limitar_valor_abaixo_do_minimo():
    assert bot.limitar(-10, 0, 100) == 0


def test_limitar_valor_acima_do_maximo():
    assert bot.limitar(150, 0, 100) == 100


def test_normalizar_angulo_positivo():
    assert bot.normalizar_angulo(200) == -160


def test_normalizar_angulo_negativo():
    assert bot.normalizar_angulo(-200) == 160


def test_normalizar_angulo_dentro_do_intervalo():
    assert bot.normalizar_angulo(90) == 90

def test_ler_bola_com_distancia_e_direcao():
    msg = "((b) 10.5 20.0)"

    resultado = bot.ler_bola(msg)

    assert resultado["distancia"] == 10.5
    assert resultado["direcao"] == 20.0
    assert resultado["variacao_distancia"] == 0.0
    assert resultado["variacao_direcao"] == 0.0


def test_ler_bola_com_variacoes():
    msg = "((b) 10.5 20.0 1.5 -2.0)"

    resultado = bot.ler_bola(msg)

    assert resultado["distancia"] == 10.5
    assert resultado["direcao"] == 20.0
    assert resultado["variacao_distancia"] == 1.5
    assert resultado["variacao_direcao"] == -2.0


def test_ler_bola_sem_bola():
    msg = "(see ((f c) 10 20))"

    resultado = bot.ler_bola(msg)

    assert resultado is None

def test_criar_padrao_gol_lado_esquerdo():
    padrao = bot.criar_padrao_gol("l")

    resultado = bot.ler_gol(
        "((g r) 50.0 10.0)",
        padrao
    )

    assert resultado["distancia"] == 50.0
    assert resultado["direcao"] == 10.0


def test_criar_padrao_gol_lado_direito():
    padrao = bot.criar_padrao_gol("r")

    resultado = bot.ler_gol(
        "((g l) 40.0 -15.0)",
        padrao
    )

    assert resultado["distancia"] == 40.0
    assert resultado["direcao"] == -15.0


def test_ler_gol_nao_encontrado():
    padrao = bot.criar_padrao_gol("l")

    resultado = bot.ler_gol(
        "((g l) 40.0 -15.0)",
        padrao
    )

    assert resultado is None

def test_perseguir_bola_alinha_direcao():
    bola = {
        "distancia": 20.0,
        "direcao": 15.0,
        "variacao_distancia": 0.0,
        "variacao_direcao": 0.0
    }

    comando = bot.perseguir_bola(bola)

    assert comando == "(turn 15.00)"


def test_perseguir_bola_corre_com_potencia_maxima():
    bola = {
        "distancia": 20.0,
        "direcao": 0.0,
        "variacao_distancia": 0.0,
        "variacao_direcao": 0.0
    }

    comando = bot.perseguir_bola(bola)

    assert comando == "(dash 100)"


def test_perseguir_bola_corre_com_potencia_intermediaria():
    bola = {
        "distancia": 10.0,
        "direcao": 0.0,
        "variacao_distancia": 0.0,
        "variacao_direcao": 0.0
    }

    comando = bot.perseguir_bola(bola)

    assert comando == "(dash 85)"


def test_perseguir_bola_reduz_potencia_perto():
    bola = {
        "distancia": 4.0,
        "direcao": 0.0,
        "variacao_distancia": 0.0,
        "variacao_direcao": 0.0
    }

    comando = bot.perseguir_bola(bola)

    assert comando == "(dash 65)"

def test_chutar_bola_alinha_antes_do_chute():
    bola = {
        "distancia": 0.5,
        "direcao": 45.0
    }

    comando = bot.chutar_bola(bola, None)

    assert comando == "(turn 45.00)"


def test_chutar_bola_sem_gol_visivel():
    bola = {
        "distancia": 0.5,
        "direcao": 0.0
    }

    comando = bot.chutar_bola(bola, None)

    assert comando == "(kick 75 0.00)"


def test_chutar_bola_gol_distante():
    bola = {
        "distancia": 0.5,
        "direcao": 0.0
    }

    gol = {
        "distancia": 30.0,
        "direcao": 15.0
    }

    comando = bot.chutar_bola(bola, gol)

    assert comando == "(kick 100 15.00)"


def test_chutar_bola_gol_distancia_intermediaria():
    bola = {
        "distancia": 0.5,
        "direcao": 0.0
    }

    gol = {
        "distancia": 15.0,
        "direcao": -10.0
    }

    comando = bot.chutar_bola(bola, gol)

    assert comando == "(kick 90 -10.00)"


def test_atacar_persegue_bola_distante():
    bola = {
        "distancia": 10.0,
        "direcao": 0.0,
        "variacao_distancia": 0.0,
        "variacao_direcao": 0.0
    }

    comando = bot.atacar(bola, None)

    assert comando == "(dash 85)"


def test_atacar_chuta_bola_proxima():
    bola = {
        "distancia": 0.5,
        "direcao": 0.0
    }

    comando = bot.atacar(bola, None)

    assert comando == "(kick 75 0.00)"


def test_tomar_decisao_com_bola_e_gol():
    bola = {
        "distancia": 0.5,
        "direcao": 0.0,
        "variacao_distancia": 0.0,
        "variacao_direcao": 0.0
    }

    msg = "((g r) 30.0 15.0)"
    padrao_gol = bot.criar_padrao_gol("l")

    comando = bot.tomar_decisao(
        msg,
        bola,
        padrao_gol
    )

    assert comando == "(kick 100 15.00)"