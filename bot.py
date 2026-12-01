
from builtins import len
import math
import re
import socket
import sys

# ==========================================================
# CONFIGURACOES
# ==========================================================

POTENCIA_CHUTE = 100

DISTANCIA_CHUTE = 1.0
DISTANCIA_APROXIMACAO = 12.0

ANGULO_ALINHAMENTO = 8
ANGULO_CHUTE = 30

FATOR_ANTECIPACAO = 0.30

TIME = sys.argv[1] if len(sys.argv) > 1 else "Campinense"

# ==========================================================
# COMUNICACAO COM O SERVIDOR
# ==========================================================

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

servidor = ("localhost", 6000)


def enviar(comando, endereco=None):
    destino = endereco if endereco is not None else servidor
    sock.sendto((comando + "\0").encode(), destino)


# Inicializa o jogador
enviar(f"(init {TIME} (version 19))")

resposta, servidor = sock.recvfrom(8192)

resposta = resposta.decode(errors="ignore")

if len(resposta) < 7:
    raise RuntimeError("Resposta de inicializacao invalida.")

lado = resposta[6]

gol_alvo = "g r" if lado == "l" else "g l"

RE_GOL = re.compile(
    r"\(\(" + re.escape(gol_alvo) +
    r"\)\s*([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)"
)

enviar("(move -10 0)")

# ==========================================================
# LEITURA DA BOLA
# ==========================================================

NUMERO = r"([-+]?\d+(?:\.\d+)?)"

PADRAO_BOLA = re.compile(
    r"\(\(b\)\s*" + NUMERO +
    r"\s+" + NUMERO +
    r"(?:\s+" + NUMERO +
    r"\s+" + NUMERO + r")?"
)


def limitar(valor, minimo, maximo):
    return max(minimo, min(valor, maximo))


def normalizar_angulo(angulo):
    while angulo > 180:
        angulo -= 360

    while angulo < -180:
        angulo += 360

    return angulo


def ler_bola(msg):

    resultado = PADRAO_BOLA.search(msg)

    if not resultado:
        return None

    distancia = float(resultado.group(1))
    direcao = float(resultado.group(2))

    variacao_distancia = (
        float(resultado.group(3))
        if resultado.group(3) else 0.0
    )

    variacao_direcao = (
        float(resultado.group(4))
        if resultado.group(4) else 0.0
    )

    return {
        "distancia": distancia,
        "direcao": direcao,
        "variacao_distancia": variacao_distancia,
        "variacao_direcao": variacao_direcao
    }


# ==========================================================
# LEITURA DO GOL ADVERSARIO
# ==========================================================

def ler_gol(msg):

    resultado = RE_GOL.search(msg)

    if not resultado:
        return None

    return {
        "distancia": float(resultado.group(1)),
        "direcao": float(resultado.group(2))
    }


# ==========================================================
# PROCURA DA BOLA
# ==========================================================

def procurar_bola():
    enviar("(turn 40)")


# ==========================================================
# PERSEGUICAO DA BOLA
# ==========================================================

def perseguir_bola(bola):

    distancia = bola["distancia"]
    direcao = bola["direcao"]

    antecipacao = limitar(
        bola["variacao_direcao"] * FATOR_ANTECIPACAO,
        -8,
        8
    )

    direcao_prevista = normalizar_angulo(
        direcao + antecipacao
    )

    # Alinha o jogador com a bola
    if abs(direcao_prevista) > ANGULO_ALINHAMENTO:

        enviar(f"(turn {direcao_prevista:.2f})")
        return

    # Ajusta a potencia conforme a distancia
    if distancia > DISTANCIA_APROXIMACAO:
        potencia = 100

    elif distancia > 5:
        potencia = 85

    else:
        potencia = 65

    enviar(f"(dash {potencia})")


# ==========================================================
# CHUTE
# ==========================================================

def chutar_bola(bola, gol):

    direcao_bola = bola["direcao"]

    # Se o gol estiver visivel, utiliza sua direcao.
    # Caso contrario, chuta para frente.
    if gol is None:
        mira = 0.0
    else:
        mira = normalizar_angulo(gol["direcao"])

    # Primeiro alinha o jogador com a bola
    if abs(direcao_bola) > ANGULO_CHUTE:

        enviar(f"(turn {direcao_bola:.2f})")
        return

    # Ajusta a potencia conforme a distancia do gol
    if gol and gol["distancia"] > 20:
        potencia = 100

    elif gol and gol["distancia"] > 8:
        potencia = 90

    else:
        potencia = 75

    potencia = limitar(potencia, 50, POTENCIA_CHUTE)

    enviar(f"(kick {potencia} {mira:.2f})")


# ==========================================================
# ESTRATEGIA OFENSIVA
# ==========================================================

def atacar(bola, gol):

    if bola["distancia"] <= DISTANCIA_CHUTE:
        chutar_bola(bola, gol)

    else:
        perseguir_bola(bola)


# ==========================================================
# TOMADA DE DECISAO
# ==========================================================

def tomar_decisao(msg, bola):

    gol = ler_gol(msg)

    atacar(bola, gol)


# ==========================================================
# LOOP PRINCIPAL
# ==========================================================

print("========================================")
print(" CAMPINENSE - INTELIGENCIA MELHORADA")
print("========================================")

sock.settimeout(2.0)

try:

    while True:

        try:

            dados, endereco = sock.recvfrom(8192)

            msg = dados.decode(
                errors="ignore"
            ).replace("\0", "")

            # Evento de gol
            if msg.startswith("(hear") and "goal_" in msg:

                print("GOOOL!", msg)

                enviar("(move -10 0)")

                continue

            # Processa somente mensagens visuais
            if not msg.startswith("(see"):
                continue

            bola = ler_bola(msg)

            # Se nao encontrar a bola, procura novamente
            if bola is None:

                procurar_bola()

                continue

            # Decide o movimento
            tomar_decisao(msg, bola)

        except socket.timeout:
            continue

        except KeyboardInterrupt:
            print("\nBot encerrado pelo usuario.")
            break

        except (OSError, ValueError) as erro:
            print("Erro de comunicacao:", erro)
            continue

except KeyboardInterrupt:
    print("\nBot encerrado pelo usuario.")

finally:

    sock.close()

    print("Bot Campinense encerrado.")