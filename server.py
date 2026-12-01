# server.py - SERVIDOR (Jugador 1). PC1: 192.168.10.10, puerto 5000.
# El servidor es el "árbitro": guarda los dos tableros, revisa los disparos y decide el ganador.
# (el menú 1 Jugar / 2 Salir lo da juego.py)
#
# Mensajes (una línea por mensaje, separados con |):
#   Cliente -> Servidor: BARCOS|A2,C5,E1     DISPARO|B3
#   Servidor -> Cliente: JUGADOR1|B3|TOCADO   ERROR|texto   RESULTADO|C4|AGUA|CONTINUA|ronda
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


# 1. Crear el socket TCP y esperar al Jugador 2
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("0.0.0.0", 5000))
s.listen(1)
print("Esperando al Jugador 2 en el puerto 5000...")
conn, addr = s.accept()
print("Jugador 2 conectado desde", addr[0])

try:
    t1 = []    # tablero del Jugador 1 (esta PC)
    t2 = []    # tablero del Jugador 2 (lo manda el cliente)
    for i in range(5):
        t1.append(["~", "~", "~", "~", "~"])
        t2.append(["~", "~", "~", "~", "~"])

    # 2. El Jugador 1 esconde sus barcos (mientras, el Jugador 2 esconde los suyos)
    n = 0
    while n < 3:
        mostrar(t1, False)
        c = input(f"Jugador 1, casilla del barco {n + 1} de 3 (ejemplo: B3): ").strip().upper()
        if len(c) != 2 or c[0] not in "ABCDE" or c[1] not in "12345":
            print("Coordenada inválida. Usa una letra de A a E y un número de 1 a 5 (ejemplo: B3).")
        elif t1["ABCDE".index(c[0])][int(c[1]) - 1] == "B":
            print(f"Ya tienes un barco en {c}. Elige otra casilla.")
        else:
            t1["ABCDE".index(c[0])][int(c[1]) - 1] = "B"
            n = n + 1
    mostrar(t1, False)

    # 3. Recibir los barcos del Jugador 2: BARCOS|A2,C5,E1 (el cliente ya los validó)
    print("Esperando los barcos del Jugador 2...")
    msg = conn.recv(1024).decode()
    if msg == "":
        raise ConnectionError("El Jugador 2 se desconecto")
    for c in msg.split("|")[1].split(","):
        t2["ABCDE".index(c[0])][int(c[1]) - 1] = "B"

    # 4. Rondas
    barcos1 = 3
    barcos2 = 3
    ronda = 1
    resultado = "CONTINUA"
    while resultado == "CONTINUA":
        print(f"\n===== RONDA {ronda} =====")
        print("Tu tablero:")
        mostrar(t1, False)
        print("Tus disparos:")
        mostrar(t2, True)
        print(f"Barcos restantes -> Jugador 1: {barcos1} | Jugador 2: {barcos2}")

        # Disparo del Jugador 1 (DF2: formato y casilla repetida)
        ok = 0
        while ok != 1:
            c = input("Jugador 1, escribe la casilla a disparar (ejemplo: B3): ").strip().upper()
            if len(c) != 2 or c[0] not in "ABCDE" or c[1] not in "12345":
                print("Coordenada inválida. Usa una letra de A a E y un número de 1 a 5 (ejemplo: B3).")
            elif t2["ABCDE".index(c[0])][int(c[1]) - 1] in "XO":
                print(f"Ya disparaste a {c}. Elige otra casilla.")
            else:
                ok = 1
        fila = "ABCDE".index(c[0])
        col = int(c[1]) - 1
        if t2[fila][col] == "B":
            t2[fila][col] = "X"
            barcos2 = barcos2 - 1
            r = "TOCADO"
            print(f"¡Tocado y hundido en {c}!")
        else:
            t2[fila][col] = "O"
            r = "AGUA"
            print(f"Agua en {c}.")
        conn.send(f"JUGADOR1|{c}|{r}".encode())          # el Jugador 2 ve el disparo
        if barcos2 == 0:
            print("Hundiste los 3 barcos. El Jugador 2 tiene un último disparo para empatar.")

        # Disparo del Jugador 2 (se valida otra vez en el servidor)
        print("Esperando el disparo del Jugador 2...")
        ok = 0
        while ok != 1:
            msg = conn.recv(1024).decode()
            if msg == "":
                raise ConnectionError("El Jugador 2 se desconecto")
            c = msg.split("|")[1]
            if len(c) != 2 or c[0] not in "ABCDE" or c[1] not in "12345":
                conn.send("ERROR|Coordenada inválida. Usa una letra de A a E y un número de 1 a 5 (ejemplo: B3).".encode())
            elif t1["ABCDE".index(c[0])][int(c[1]) - 1] in "XO":
                conn.send(f"ERROR|Ya disparaste a {c}. Elige otra casilla.".encode())
            else:
                ok = 1
        fila = "ABCDE".index(c[0])
        col = int(c[1]) - 1
        if t1[fila][col] == "B":
            t1[fila][col] = "X"
            barcos1 = barcos1 - 1
            r = "TOCADO"
            print(f"Jugador 2: ¡Tocado y hundido en {c}!")
        else:
            t1[fila][col] = "O"
            r = "AGUA"
            print(f"Jugador 2: Agua en {c}.")

        # Fin de la ronda: decidir resultado (DF3)
        if barcos1 == 0 and barcos2 == 0:
            resultado = "EMPATE"
            print(f"Empate: ambos jugadores hundieron los 3 barcos en la ronda {ronda}.")
        elif barcos2 == 0:
            resultado = "GANA1"
            print("Ganador: Jugador 1")
        elif barcos1 == 0:
            resultado = "GANA2"
            print("Ganador: Jugador 2")
        conn.send(f"RESULTADO|{c}|{r}|{resultado}|{ronda}".encode())
        ronda = ronda + 1

except (ConnectionError, OSError) as e:
    print("Error de red:", e)
conn.close()
s.close()
