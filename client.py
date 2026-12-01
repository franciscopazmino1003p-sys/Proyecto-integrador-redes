# client.py - CLIENTE (Jugador 2). PC2: 192.168.10.11. Se conecta a la PC1 (192.168.10.10:5000).
# (el menú 1 Jugar / 2 Salir lo da juego.py)
import socket


def mostrar(tablero, esconder):
    print("    1 2 3 4 5")
    letras = "ABCDE"
    for i in range(5):
        linea = "  " + letras[i] + " "
        for j in range(5):
            if esconder and tablero[i][j] == "B":
                linea = linea + "~ "
            else:
                linea = linea + tablero[i][j] + " "
        print(linea)


ip = input("IP del servidor (Enter = 192.168.10.10): ").strip()
if ip == "":
    ip = "192.168.10.10"

c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    c.connect((ip, 5000))
    print("Conectado al servidor. Eres el Jugador 2.")

    mio = []        # mis barcos y los disparos que recibo
    disparos = []   # mis disparos al Jugador 1
    for i in range(5):
        mio.append(["~", "~", "~", "~", "~"])
        disparos.append(["~", "~", "~", "~", "~"])

    # 1. Esconder mis 3 barcos y enviarlos: BARCOS|A2,C5,E1
    lista = []
    while len(lista) < 3:
        mostrar(mio, False)
        t = input(f"Jugador 2, casilla del barco {len(lista) + 1} de 3 (ejemplo: B3): ").strip().upper()
        if len(t) != 2 or t[0] not in "ABCDE" or t[1] not in "12345":
            print("Coordenada inválida. Usa una letra de A a E y un número de 1 a 5 (ejemplo: B3).")
        elif t in lista:
            print(f"Ya tienes un barco en {t}. Elige otra casilla.")
        else:
            lista.append(t)
            mio["ABCDE".index(t[0])][int(t[1]) - 1] = "B"
    mostrar(mio, False)
    c.send(f"BARCOS|{lista[0]},{lista[1]},{lista[2]}".encode())

    mis_barcos = 3
    barcos_rival = 3
    resultado = "CONTINUA"
    while resultado == "CONTINUA":

        # 2. Recibir el disparo del Jugador 1: JUGADOR1|B3|TOCADO
        print("\nEsperando el disparo del Jugador 1...")
        msg = c.recv(1024).decode()
        if msg == "":
            raise ConnectionError("El servidor se desconecto")
        p = msg.split("|")
        fila = "ABCDE".index(p[1][0])
        col = int(p[1][1]) - 1
        if p[2] == "TOCADO":
            mio[fila][col] = "X"
            mis_barcos = mis_barcos - 1
            print(f"Jugador 1: ¡Tocado y hundido en {p[1]}!")
        else:
            mio[fila][col] = "O"
            print(f"Jugador 1: Agua en {p[1]}.")
        if mis_barcos == 0:
            print("El Jugador 1 hundió los 3 barcos. El Jugador 2 tiene un último disparo para empatar.")

        # 3. Mi turno
        print("Tu tablero:")
        mostrar(mio, False)
        print("Tus disparos:")
        mostrar(disparos, False)
        print(f"Barcos restantes -> Jugador 1: {barcos_rival} | Jugador 2: {mis_barcos}")

        # Validar mi disparo (DF2) y enviarlo: DISPARO|C4
        ok = 0
        while ok != 1:
            t = input("Jugador 2, escribe la casilla a disparar (ejemplo: B3): ").strip().upper()
            if len(t) != 2 or t[0] not in "ABCDE" or t[1] not in "12345":
                print("Coordenada inválida. Usa una letra de A a E y un número de 1 a 5 (ejemplo: B3).")
            elif disparos["ABCDE".index(t[0])][int(t[1]) - 1] != "~":
                print(f"Ya disparaste a {t}. Elige otra casilla.")
            else:
                c.send(f"DISPARO|{t}".encode())
                msg = c.recv(1024).decode()
                if msg == "":
                    raise ConnectionError("El servidor se desconecto")
                if msg.startswith("ERROR"):
                    print(msg.split("|")[1])
                else:
                    ok = 1

        # 4. Resultado de mi disparo y de la ronda: RESULTADO|C4|AGUA|CONTINUA|ronda
        p = msg.split("|")
        fila = "ABCDE".index(p[1][0])
        col = int(p[1][1]) - 1
        if p[2] == "TOCADO":
            disparos[fila][col] = "X"
            barcos_rival = barcos_rival - 1
            print(f"¡Tocado y hundido en {p[1]}!")
        else:
            disparos[fila][col] = "O"
            print(f"Agua en {p[1]}.")

        resultado = p[3]
        if resultado == "EMPATE":
            print(f"Empate: ambos jugadores hundieron los 3 barcos en la ronda {p[4]}.")
        elif resultado == "GANA1":
            print("Ganador: Jugador 1")
        elif resultado == "GANA2":
            print("Ganador: Jugador 2")

except (ConnectionError, OSError) as e:
    print("Error de red:", e)
c.close()
