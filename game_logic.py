# game_logic.py - MODO LOCAL: 2 jugadores en la misma computadora
# Tablero de 5 x 5 (filas A-E, columnas 1-5) y 3 barcos por jugador.
# Marcas: ~ = mar, B = barco, X = tocado, O = agua


def mostrar(tablero, esconder):
    # Dibuja el tablero. Si esconder es True, los barcos del rival se ven como mar.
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


seguir = "S"
while seguir == "S":

    # Tableros vacíos
    t1 = []
    t2 = []
    for i in range(5):
        t1.append(["~", "~", "~", "~", "~"])
        t2.append(["~", "~", "~", "~", "~"])

    # 1. Cada jugador esconde sus 3 barcos (RF-02, RF-03)
    for j in [1, 2]:
        print("\n" * 40)                       # tapa la pantalla
        input(f"Pasa la computadora al Jugador {j} y presiona Enter.")
        if j == 1:
            t = t1
        else:
            t = t2
        n = 0
        while n < 3:
            mostrar(t, False)
            c = input(f"Jugador {j}, casilla del barco {n + 1} de 3 (ejemplo: B3): ").strip().upper()
            if len(c) != 2 or c[0] not in "ABCDE" or c[1] not in "12345":
                print("Coordenada inválida. Usa una letra de A a E y un número de 1 a 5 (ejemplo: B3).")
            elif t["ABCDE".index(c[0])][int(c[1]) - 1] == "B":
                print(f"Ya tienes un barco en {c}. Elige otra casilla.")
            else:
                t["ABCDE".index(c[0])][int(c[1]) - 1] = "B"
                n = n + 1
        mostrar(t, False)
        input("Presiona Enter para ocultar tu tablero.")

    # 2. Rondas de disparos: siempre dispara J1 y después J2
    barcos1 = 3
    barcos2 = 3
    ronda = 1
    ganador = 0
    while ganador == 0:
        for j in [1, 2]:
            print("\n" * 40)
            input(f"Pasa la computadora al Jugador {j} y presiona Enter.")
            if j == 1:
                mio = t1
                rival = t2
            else:
                mio = t2
                rival = t1

            print(f"----- Ronda {ronda} - Turno del Jugador {j} -----")
            if j == 2 and barcos2 == 0:
                print("El Jugador 1 hundió los 3 barcos. El Jugador 2 tiene un último disparo para empatar.")
            print("Tu tablero:")
            mostrar(mio, False)
            print("Tus disparos:")
            mostrar(rival, True)
            print(f"Barcos restantes del Jugador 1: {barcos1}")
            print(f"Barcos restantes del Jugador 2: {barcos2}")

            # Validar el disparo (DF2): formato y casilla repetida
            ok = 0
            while ok != 1:
                c = input(f"Jugador {j}, escribe la casilla a disparar (ejemplo: B3): ").strip().upper()
                if len(c) != 2 or c[0] not in "ABCDE" or c[1] not in "12345":
                    print("Coordenada inválida. Usa una letra de A a E y un número de 1 a 5 (ejemplo: B3).")
                else:
                    fila = "ABCDE".index(c[0])
                    col = int(c[1]) - 1
                    if rival[fila][col] == "X" or rival[fila][col] == "O":
                        print(f"Ya disparaste a {c}. Elige otra casilla.")
                    else:
                        ok = 1

            # Tocado o agua (RF-10, RF-11)
            if rival[fila][col] == "B":
                rival[fila][col] = "X"
                print(f"¡Tocado y hundido en {c}!")
                if j == 1:
                    barcos2 = barcos2 - 1
                else:
                    barcos1 = barcos1 - 1
            else:
                rival[fila][col] = "O"
                print(f"Agua en {c}.")
            input("Presiona Enter para terminar tu turno.")

        # 3. Fin de la ronda: decidir resultado (DF3)
        print("\n" * 40)
        if barcos1 == 0 and barcos2 == 0:
            print(f"Empate: ambos jugadores hundieron los 3 barcos en la ronda {ronda}.")
            ganador = 3
        elif barcos2 == 0:
            print("Ganador: Jugador 1")
            ganador = 1
        elif barcos1 == 0:
            print("Ganador: Jugador 2")
            ganador = 2
        else:
            ronda = ronda + 1

    # 4. ¿Otra partida? Solo acepta S o N (RF-16, RF-17)
    seguir = ""
    while seguir != "S" and seguir != "N":
        seguir = input("¿Jugar otra partida? (S/N) ").strip().upper()
        if seguir != "S" and seguir != "N":
            print("Respuesta inválida. Escribe S o N.")

print("Gracias por jugar.")
