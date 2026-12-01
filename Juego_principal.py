# Juego_principal.py
# BATALLA NAVAL con VENTANA: menú + modo local + servidor + cliente en un solo archivo.
# Tablero de 5 x 5 (filas A-E, columnas 1-5) y 3 barcos por jugador. Se juega con clic.
#
# Ejecutar: python3 Juego_principal.py   (no hay que instalar nada: tkinter viene con Python)
# Red: PC1 = servidor (Jugador 1, 192.168.10.10) · PC2 = cliente (Jugador 2) · puerto TCP 5000
#
# Mensajes en red (una línea por mensaje, separados con |):
#   Cliente -> Servidor: BARCOS|A2,C5,E1     DISPARO|B3
#   Servidor -> Cliente: INICIO   JUGADOR1|B3|TOCADO   ERROR|texto   RESULTADO|C4|AGUA|CONTINUA|ronda

import tkinter as tk
import socket
import random

PUERTO = 5000
IP_SERVIDOR = "192.168.10.10"
LETRAS = "ABCDE"

# ----------------------------------------------------------------------
# FRASES (se elige una al azar en cada disparo)
# ----------------------------------------------------------------------
frases_acierto = [
    "¡Tocado! Tu flota tiene menos defensa que un castillo de arena en marea alta.",
    "¡Directo al blanco! ¿Seguro que no estacionaste tus barcos en fila india?",
    "¡Boom! Otro barco al fondo... ve sacando el snorkel y el flotador de patito.",
    "¡Acierto! Mi radar funciona mejor que tu estrategia para esconder barcos.",
    "¡Impacto confirmado! Ese barco ya es historia... y arrecife artificial.",
    "¡Tocado! Si sigues así, el océano va a quedar desierto y yo sin puntería.",
    "¡En el clavo! ¿Le pusiste GPS a tus barcos para que me digan dónde están?",
    "¡Golpe directo! Tu capitán acaba de renunciar y pidió asilo en una balsa.",
    "¡Boom! Un disparo más y en vez de batalla naval vamos a jugar a los submarinos hundidos.",
    "¡Acerté! Me siento como almirante con puntería láser... y tú como blanco fácil.",
]
frases_fallo = [
    "¡Fallaste! Ni siquiera le atinaste al océano, le diste a un charco.",
    "¡Fallaste! Tu puntería necesita lentes de aumento y un milagro.",
    "¡Fallaste! Ahí no había ni un barco, ni un pez, ni una burbuja.",
    "¡Fallaste! Qué manera tan elegante de regalarme otro turno.",
    "¡Fallaste! Te juro que el agua se quitó para no mancharse con tu tiro.",
    "¡Fallaste! Si así disparas, tus barcos están a salvo... de ti mismo.",
    "¡Fallaste! Hasta el torpedo se devolvió de la vergüenza.",
    "¡Fallaste! Buen intento, casi le das a la nada absoluta.",
    "¡Fallaste! Ya mejor di que estás regando el mar.",
    "¡Fallaste! Otra vez será, campeón de los tiros al aire.",
]

# ----------------------------------------------------------------------
# COLORES
# ----------------------------------------------------------------------
FONDO = "#0b2545"
BLANCO = "#ffffff"
AZUL_J1 = "#4ea8de"
NARANJA_J2 = "#f4a261"
VERDE = "#2ecc71"
ROJO = "#ff6b6b"
AMARILLO = "#f1c40f"
MAR = "#1f6fb2"
GRIS_BARCO = "#7f8c8d"
ROJO_TOCADO = "#e63946"
CELESTE_AGUA = "#a8dadc"

# ----------------------------------------------------------------------
# VARIABLES DEL JUEGO
# ----------------------------------------------------------------------
# Modo local
tablero1 = []
tablero2 = []
jugador = 1           # jugador que tiene la computadora
fase = ""             # "colocar" o "disparar"
ya_disparo = False

# Modo en red
srv = None            # socket del servidor (solo en la PC1)
conn = None           # conexión con el otro jugador
buffer = ""           # pedazos de mensajes que todavía no terminan
yo = 0                # 1 = soy el servidor (Jugador 1), 2 = soy el cliente (Jugador 2)
mio = []              # mi tablero (mis barcos)
rival = []            # tablero del rival (el servidor guarda sus barcos; el cliente, solo sus disparos)
yo_listo = False      # ya escondí mis barcos
rival_listo = False   # el rival ya escondió sus barcos (lo usa el servidor)
mi_turno = False
jugando_red = False

# Los dos modos
ronda = 1
mensaje = ""
frase = ""
color_mensaje = BLANCO


# ======================================================================
# FUNCIONES DE AYUDA
# ======================================================================
def crear_tablero():
    tablero = []
    for i in range(5):
        tablero.append(["~", "~", "~", "~", "~"])
    return tablero


def contar(tablero, marca):
    # Cuenta cuántas casillas tienen esa marca ("B" = barcos que quedan, "X" = tocados)
    cantidad = 0
    for fila in tablero:
        for casilla in fila:
            if casilla == marca:
                cantidad = cantidad + 1
    return cantidad


def nombre(fila, col):
    return LETRAS[fila] + str(col + 1)          # (1, 2) -> "B3"


def posicion(casilla):
    return [LETRAS.index(casilla[0]), int(casilla[1]) - 1]     # "B3" -> [1, 2]


def color_de(numero):
    if numero == 1:
        return AZUL_J1
    return NARANJA_J2


def mi_ip():
    # Averigua la IP de esta computadora en la red (para mostrarla en el servidor)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "revisa tu IP con ipconfig o ip a"


# ======================================================================
# DIBUJAR EN LA VENTANA
# ======================================================================
def borrar_pantalla():
    for cosa in marco.winfo_children():
        cosa.destroy()


def poner_texto(donde, contenido, tamano, color):
    etiqueta = tk.Label(donde, text=contenido, font=("Segoe UI", tamano, "bold"),
                        fg=color, bg=FONDO, wraplength=1000)
    etiqueta.pack(pady=4)


def poner_boton(contenido, funcion, color):
    boton = tk.Button(marco, text=contenido, command=funcion, font=("Segoe UI", 16, "bold"),
                      bg=color, fg=FONDO, padx=24, pady=8, cursor="hand2", width=28)
    boton.pack(pady=8)


def dibujar_tablero(donde, tablero, esconder, funcion_clic):
    # Dibuja el tablero. Si funcion_clic no es None, se puede hacer clic en las casillas.
    cuadro = tk.Frame(donde, bg=FONDO)
    cuadro.pack(pady=6)
    for j in range(5):
        tk.Label(cuadro, text=str(j + 1), font=("Segoe UI", 16, "bold"),
                 fg=BLANCO, bg=FONDO).grid(row=0, column=j + 1)
    for i in range(5):
        tk.Label(cuadro, text=LETRAS[i], font=("Segoe UI", 16, "bold"),
                 fg=BLANCO, bg=FONDO, width=2).grid(row=i + 1, column=0)
        for j in range(5):
            marca = tablero[i][j]
            if esconder and marca == "B":
                marca = "~"
            if marca == "B":
                color = GRIS_BARCO
            elif marca == "X":
                color = ROJO_TOCADO
            elif marca == "O":
                color = CELESTE_AGUA
            else:
                color = MAR
                marca = ""
            casilla = tk.Label(cuadro, text=marca, font=("Segoe UI", 20, "bold"),
                               bg=color, fg=BLANCO, width=4, height=2, relief="raised")
            casilla.grid(row=i + 1, column=j + 1, padx=2, pady=2)
            if funcion_clic != None:
                casilla.fila = i
                casilla.col = j
                casilla.configure(cursor="hand2")
                casilla.bind("<Button-1>", funcion_clic)


def dos_tableros(tablero_izq, titulo_izq, tablero_der, titulo_der, color_titulo, funcion_clic,
                 texto_izq, texto_der):
    # Mi tablero a la izquierda y el del rival (escondido) a la derecha
    zona = tk.Frame(marco, bg=FONDO)
    zona.pack(pady=6)
    izquierda = tk.Frame(zona, bg=FONDO)
    izquierda.pack(side="left", padx=30)
    poner_texto(izquierda, titulo_izq, 18, BLANCO)
    dibujar_tablero(izquierda, tablero_izq, False, None)
    poner_texto(izquierda, texto_izq, 14, BLANCO)
    derecha = tk.Frame(zona, bg=FONDO)
    derecha.pack(side="left", padx=30)
    poner_texto(derecha, titulo_der, 18, color_titulo)
    dibujar_tablero(derecha, tablero_der, True, funcion_clic)
    poner_texto(derecha, texto_der, 14, BLANCO)


# ======================================================================
# MENÚ PRINCIPAL (DF1)
# ======================================================================
def pantalla_menu():
    cerrar_red()
    borrar_pantalla()
    poner_texto(marco, "BATALLA NAVAL", 48, AZUL_J1)
    poner_texto(marco, "Tablero de 5 x 5 · 3 barcos por jugador · se juega con clic", 16, BLANCO)
    poner_texto(marco, "", 8, BLANCO)
    poner_boton("Jugar en esta computadora", empezar_local, VERDE)
    poner_boton("Crear partida en red (Jugador 1)", crear_partida, AZUL_J1)
    poner_boton("Unirse a partida en red (Jugador 2)", pantalla_unirse, NARANJA_J2)
    poner_boton("Salir", salir, ROJO)


def salir():
    cerrar_red()
    borrar_pantalla()
    poner_texto(marco, "Gracias por jugar.", 36, AZUL_J1)
    ventana.after(1200, ventana.destroy)


# ======================================================================
# MODO LOCAL (2 jugadores en la misma computadora)
# ======================================================================
def empezar_local():
    global tablero1, tablero2, jugador, ronda, fase, mensaje, frase, ya_disparo
    tablero1 = crear_tablero()
    tablero2 = crear_tablero()
    jugador = 1
    ronda = 1
    fase = "colocar"
    mensaje = ""
    frase = ""
    ya_disparo = False
    local_pasar()


def local_pasar():
    borrar_pantalla()
    poner_texto(marco, "Pasa la computadora al", 26, BLANCO)
    poner_texto(marco, "Jugador " + str(jugador), 54, color_de(jugador))
    poner_texto(marco, "El otro jugador no debe mirar la pantalla.", 16, BLANCO)
    poner_boton("Soy el Jugador " + str(jugador) + ", continuar", local_continuar, color_de(jugador))


def local_continuar():
    if fase == "colocar":
        local_colocar()
    else:
        local_turno()


def local_colocar():
    borrar_pantalla()
    if jugador == 1:
        tablero = tablero1
    else:
        tablero = tablero2
    colocados = contar(tablero, "B")
    poner_texto(marco, "Jugador " + str(jugador) + ": esconde tus 3 barcos", 26, color_de(jugador))
    poner_texto(marco, "Barcos colocados: " + str(colocados) + " de 3", 18, BLANCO)
    if colocados < 3:
        dibujar_tablero(marco, tablero, False, local_clic)
        poner_texto(marco, mensaje, 16, color_mensaje)
    else:
        dibujar_tablero(marco, tablero, False, None)
        poner_texto(marco, mensaje, 16, color_mensaje)
        poner_boton("Listo, ocultar mi tablero", local_barcos_listos, color_de(jugador))


def local_barcos_listos():
    global jugador, fase, mensaje
    mensaje = ""
    if jugador == 1:
        jugador = 2
    else:
        jugador = 1
        fase = "disparar"
    local_pasar()


def local_turno():
    borrar_pantalla()
    if jugador == 1:
        propio = tablero1
        otro = tablero2
    else:
        propio = tablero2
        otro = tablero1
    poner_texto(marco, "Ronda " + str(ronda) + "  ·  Turno del Jugador " + str(jugador), 26, color_de(jugador))
    if jugador == 2 and contar(tablero2, "B") == 0:
        poner_texto(marco, "El Jugador 1 hundió los 3 barcos. El Jugador 2 tiene un último disparo para empatar.", 16, ROJO)
    if ya_disparo:
        clic = None
        titulo = "Disparos al rival"
    else:
        clic = local_clic
        titulo = "¡Haz clic aquí para disparar!"
    dos_tableros(propio, "Tu tablero", otro, titulo, color_de(jugador), clic,
                 "Barcos restantes del Jugador " + str(jugador) + ": " + str(contar(propio, "B")),
                 "Barcos restantes del Jugador " + str(3 - jugador) + ": " + str(contar(otro, "B")))
    poner_texto(marco, mensaje, 22, color_mensaje)
    poner_texto(marco, frase, 16, BLANCO)
    if ya_disparo:
        poner_boton("Terminar mi turno", local_terminar_turno, color_de(jugador))


def local_clic(evento):
    global mensaje, frase, color_mensaje, ya_disparo
    fila = evento.widget.fila
    col = evento.widget.col
    casilla = nombre(fila, col)
    if fase == "colocar":
        if jugador == 1:
            tablero = tablero1
        else:
            tablero = tablero2
        if tablero[fila][col] == "B":
            mensaje = "Ya tienes un barco en " + casilla + ". Elige otra casilla."
            color_mensaje = ROJO
        else:
            tablero[fila][col] = "B"
            mensaje = "Barco colocado en " + casilla + "."
            color_mensaje = VERDE
        local_colocar()
    else:
        if jugador == 1:
            otro = tablero2
        else:
            otro = tablero1
        if otro[fila][col] == "X" or otro[fila][col] == "O":
            mensaje = "Ya disparaste a " + casilla + ". Elige otra casilla."
            frase = ""
            color_mensaje = ROJO
        elif otro[fila][col] == "B":
            otro[fila][col] = "X"
            mensaje = "¡Tocado y hundido en " + casilla + "!"
            frase = random.choice(frases_acierto)
            color_mensaje = VERDE
            ya_disparo = True
        else:
            otro[fila][col] = "O"
            mensaje = "Agua en " + casilla + "."
            frase = random.choice(frases_fallo)
            color_mensaje = CELESTE_AGUA
            ya_disparo = True
        local_turno()


def local_terminar_turno():
    global jugador, ronda, ya_disparo, mensaje, frase
    mensaje = ""
    frase = ""
    ya_disparo = False
    if jugador == 1:
        jugador = 2
        local_pasar()
        return
    # Fin de la ronda: decidir resultado (DF3)
    barcos1 = contar(tablero1, "B")
    barcos2 = contar(tablero2, "B")
    if barcos1 == 0 and barcos2 == 0:
        pantalla_final("Empate: ambos jugadores hundieron los 3 barcos en la ronda " + str(ronda) + ".",
                       AMARILLO, tablero1, tablero2, True)
    elif barcos2 == 0:
        pantalla_final("Ganador: Jugador 1", AZUL_J1, tablero1, tablero2, True)
    elif barcos1 == 0:
        pantalla_final("Ganador: Jugador 2", NARANJA_J2, tablero1, tablero2, True)
    else:
        ronda = ronda + 1
        jugador = 1
        local_pasar()


def pantalla_final(texto, color, tab1, tab2, es_local):
    borrar_pantalla()
    poner_texto(marco, texto, 40, color)
    zona = tk.Frame(marco, bg=FONDO)
    zona.pack(pady=10)
    lado1 = tk.Frame(zona, bg=FONDO)
    lado1.pack(side="left", padx=30)
    poner_texto(lado1, "Tablero del Jugador 1", 16, AZUL_J1)
    dibujar_tablero(lado1, tab1, False, None)
    lado2 = tk.Frame(zona, bg=FONDO)
    lado2.pack(side="left", padx=30)
    poner_texto(lado2, "Tablero del Jugador 2", 16, NARANJA_J2)
    dibujar_tablero(lado2, tab2, False, None)
    if es_local:
        poner_boton("Jugar otra partida", empezar_local, VERDE)
    poner_boton("Volver al menú", pantalla_menu, ROJO)


# ======================================================================
# MODO EN RED: ENVIAR Y RECIBIR MENSAJES
# ======================================================================
def enviar(texto):
    # Envía un mensaje. El \n marca dónde termina.
    try:
        conn.sendall((texto + "\n").encode("utf-8"))
    except OSError:
        pantalla_desconexion()


def revisar_red():
    # Cada 100 ms revisa si llegó un mensaje (así la ventana nunca se congela)
    global buffer
    if conn == None or jugando_red == False:
        return
    try:
        datos = conn.recv(1024).decode("utf-8")
        if datos == "":
            pantalla_desconexion()          # el otro jugador cerró el juego
            return
        buffer = buffer + datos
    except BlockingIOError:
        pass                                # todavía no llegó nada
    except OSError:
        pantalla_desconexion()
        return
    while "\n" in buffer:                   # procesar cada mensaje completo
        linea = buffer.split("\n")[0]
        buffer = buffer[len(linea) + 1:]
        procesar(linea)
    if jugando_red:
        ventana.after(100, revisar_red)


def cerrar_red():
    global conn, srv, jugando_red
    jugando_red = False
    if conn != None:
        conn.close()
        conn = None
    if srv != None:
        srv.close()
        srv = None


def pantalla_desconexion():
    cerrar_red()
    borrar_pantalla()
    poner_texto(marco, "El rival se desconectó.", 36, ROJO)
    poner_texto(marco, "La partida terminó.", 18, BLANCO)
    poner_boton("Volver al menú", pantalla_menu, AZUL_J1)


# ======================================================================
# MODO EN RED: CONECTARSE
# ======================================================================
def crear_partida():
    # SERVIDOR (Jugador 1): crear el socket y esperar al Jugador 2
    global srv
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        srv.bind(("0.0.0.0", PUERTO))
        srv.listen(1)
    except OSError:
        cerrar_red()
        borrar_pantalla()
        poner_texto(marco, "No se pudo abrir el puerto " + str(PUERTO) + ".", 26, ROJO)
        poner_texto(marco, "¿Ya hay otro servidor abierto?", 18, BLANCO)
        poner_boton("Volver al menú", pantalla_menu, AZUL_J1)
        return
    srv.setblocking(False)                  # para que la ventana no se congele
    borrar_pantalla()
    poner_texto(marco, "Eres el Jugador 1 (servidor)", 30, AZUL_J1)
    poner_texto(marco, "Esperando que el Jugador 2 se conecte...", 20, BLANCO)
    poner_texto(marco, "Tu IP: " + mi_ip() + "   ·   Puerto: " + str(PUERTO), 20, AMARILLO)
    poner_boton("Cancelar", pantalla_menu, ROJO)
    ventana.after(200, esperar_conexion)


def esperar_conexion():
    global conn, srv
    if srv == None:                         # se canceló
        return
    try:
        conn, direccion = srv.accept()
    except BlockingIOError:
        ventana.after(200, esperar_conexion)    # nadie todavía: volver a revisar
        return
    conn.setblocking(False)
    empezar_red(1)


def pantalla_unirse():
    # CLIENTE (Jugador 2): escribir la IP del servidor
    borrar_pantalla()
    poner_texto(marco, "Eres el Jugador 2 (cliente)", 30, NARANJA_J2)
    poner_texto(marco, "Escribe la IP del servidor:", 20, BLANCO)
    global caja_ip
    caja_ip = tk.Entry(marco, font=("Segoe UI", 20), width=16, justify="center")
    caja_ip.insert(0, IP_SERVIDOR)
    caja_ip.pack(pady=10)
    poner_boton("Conectar", conectar, NARANJA_J2)
    poner_boton("Volver al menú", pantalla_menu, ROJO)


def conectar():
    global conn
    ip = caja_ip.get().strip()
    try:
        conn = socket.create_connection((ip, PUERTO), timeout=5)   # esperar máximo 5 segundos
    except OSError:
        conn = None
        borrar_pantalla()
        poner_texto(marco, "No se pudo conectar a " + ip, 26, ROJO)
        poner_texto(marco, "Revisa la IP y que el servidor esté esperando.", 18, BLANCO)
        poner_boton("Intentar otra vez", pantalla_unirse, NARANJA_J2)
        poner_boton("Volver al menú", pantalla_menu, ROJO)
        return
    conn.setblocking(False)
    empezar_red(2)


# ======================================================================
# MODO EN RED: LA PARTIDA
# ======================================================================
def empezar_red(numero):
    global yo, mio, rival, yo_listo, rival_listo, mi_turno, ronda, mensaje, frase, buffer, jugando_red
    yo = numero
    mio = crear_tablero()
    rival = crear_tablero()
    yo_listo = False
    rival_listo = False
    mi_turno = False
    ronda = 1
    mensaje = ""
    frase = ""
    buffer = ""
    jugando_red = True
    red_colocar()
    ventana.after(100, revisar_red)


def red_colocar():
    borrar_pantalla()
    colocados = contar(mio, "B")
    poner_texto(marco, "Jugador " + str(yo) + ": esconde tus 3 barcos", 26, color_de(yo))
    poner_texto(marco, "Barcos colocados: " + str(colocados) + " de 3", 18, BLANCO)
    if colocados < 3:
        dibujar_tablero(marco, mio, False, red_clic_colocar)
        poner_texto(marco, mensaje, 16, color_mensaje)
    else:
        dibujar_tablero(marco, mio, False, None)
        poner_texto(marco, mensaje, 16, color_mensaje)
        poner_boton("Listo", red_barcos_listos, color_de(yo))


def red_clic_colocar(evento):
    global mensaje, color_mensaje
    fila = evento.widget.fila
    col = evento.widget.col
    if mio[fila][col] == "B":
        mensaje = "Ya tienes un barco en " + nombre(fila, col) + ". Elige otra casilla."
        color_mensaje = ROJO
    else:
        mio[fila][col] = "B"
        mensaje = "Barco colocado en " + nombre(fila, col) + "."
        color_mensaje = VERDE
    red_colocar()


def red_barcos_listos():
    global yo_listo, mensaje
    yo_listo = True
    mensaje = ""
    if yo == 2:
        # El cliente envía sus barcos al servidor: BARCOS|A2,C5,E1
        lista = []
        for i in range(5):
            for j in range(5):
                if mio[i][j] == "B":
                    lista.append(nombre(i, j))
        enviar("BARCOS|" + lista[0] + "," + lista[1] + "," + lista[2])
        pantalla_espera("Esperando al Jugador 1...")
    elif rival_listo:
        iniciar_rondas()
    else:
        pantalla_espera("Esperando que el Jugador 2 esconda sus barcos...")


def pantalla_espera(texto):
    borrar_pantalla()
    poner_texto(marco, texto, 26, BLANCO)
    dibujar_tablero(marco, mio, False, None)


def iniciar_rondas():
    # Solo el servidor: los dos ya escondieron sus barcos
    global mi_turno
    enviar("INICIO")
    if jugando_red == False:                # se cortó la conexión
        return
    mi_turno = True
    red_turno()


def red_turno():
    borrar_pantalla()
    poner_texto(marco, "Ronda " + str(ronda) + "  ·  Eres el Jugador " + str(yo), 26, color_de(yo))
    if contar(mio, "B") == 0 or (yo == 1 and contar(rival, "B") == 0):
        poner_texto(marco, "El Jugador 1 hundió los 3 barcos. El Jugador 2 tiene un último disparo para empatar.", 16, ROJO)
    if mi_turno:
        titulo = "¡Tu turno! Haz clic para disparar"
        clic = red_clic_disparar
    else:
        titulo = "Esperando el disparo del Jugador " + str(3 - yo) + "..."
        clic = None
    dos_tableros(mio, "Tu tablero", rival, titulo, color_de(yo), clic,
                 "Tus barcos: " + str(contar(mio, "B")),
                 "Barcos del rival hundidos: " + str(contar(rival, "X")) + " de 3")
    poner_texto(marco, mensaje, 22, color_mensaje)
    poner_texto(marco, frase, 16, BLANCO)


def red_clic_disparar(evento):
    global mi_turno, mensaje, frase, color_mensaje
    fila = evento.widget.fila
    col = evento.widget.col
    casilla = nombre(fila, col)
    if rival[fila][col] == "X" or rival[fila][col] == "O":
        mensaje = "Ya disparaste a " + casilla + ". Elige otra casilla."
        frase = ""
        color_mensaje = ROJO
        red_turno()
        return
    mi_turno = False

    if yo == 2:
        # El cliente envía su disparo y espera el RESULTADO del servidor
        enviar("DISPARO|" + casilla)
        if jugando_red == False:            # se cortó la conexión
            return
        mensaje = "Disparo enviado a " + casilla + "..."
        frase = ""
        color_mensaje = BLANCO
        red_turno()
        return

    # El servidor (Jugador 1) revisa su propio disparo
    if rival[fila][col] == "B":
        rival[fila][col] = "X"
        resultado = "TOCADO"
    else:
        rival[fila][col] = "O"
        resultado = "AGUA"
    mostrar_disparo("Tu disparo", casilla, resultado)
    enviar("JUGADOR1|" + casilla + "|" + resultado)       # el Jugador 2 ve el disparo
    if jugando_red == False:                # se cortó la conexión
        return
    red_turno()


def mostrar_disparo(quien, casilla, resultado):
    global mensaje, frase, color_mensaje
    if resultado == "TOCADO":
        mensaje = quien + ": ¡Tocado y hundido en " + casilla + "!"
        frase = random.choice(frases_acierto)
        color_mensaje = VERDE
    else:
        mensaje = quien + ": Agua en " + casilla + "."
        frase = random.choice(frases_fallo)
        color_mensaje = CELESTE_AGUA


def procesar(linea):
    # Qué hacer con cada mensaje que llega por la red
    global rival_listo, mi_turno, ronda, mensaje, frase, color_mensaje
    partes = linea.split("|")
    comando = partes[0]

    # --- Mensajes que recibe el SERVIDOR ---
    if comando == "BARCOS":                 # BARCOS|A2,C5,E1
        for casilla in partes[1].split(","):
            p = posicion(casilla)
            rival[p[0]][p[1]] = "B"
        rival_listo = True
        if yo_listo:
            iniciar_rondas()

    elif comando == "DISPARO":              # DISPARO|C4 (se valida otra vez en el servidor)
        casilla = partes[1]
        p = posicion(casilla)
        if mio[p[0]][p[1]] == "X" or mio[p[0]][p[1]] == "O":
            enviar("ERROR|Ya disparaste a " + casilla + ". Elige otra casilla.")
            return
        if mio[p[0]][p[1]] == "B":
            mio[p[0]][p[1]] = "X"
            resultado = "TOCADO"
        else:
            mio[p[0]][p[1]] = "O"
            resultado = "AGUA"
        mostrar_disparo("Jugador 2", casilla, resultado)

        # Fin de la ronda: decidir resultado (DF3)
        barcos1 = contar(mio, "B")
        barcos2 = contar(rival, "B")
        if barcos1 == 0 and barcos2 == 0:
            fin = "EMPATE"
        elif barcos2 == 0:
            fin = "GANA1"
        elif barcos1 == 0:
            fin = "GANA2"
        else:
            fin = "CONTINUA"
        enviar("RESULTADO|" + casilla + "|" + resultado + "|" + fin + "|" + str(ronda))
        if jugando_red == False:            # se cortó la conexión
            return
        if fin == "CONTINUA":
            ronda = ronda + 1
            mi_turno = True
            red_turno()
        else:
            red_final(fin)

    # --- Mensajes que recibe el CLIENTE ---
    elif comando == "INICIO":
        mi_turno = False
        red_turno()

    elif comando == "JUGADOR1":             # JUGADOR1|B3|TOCADO
        p = posicion(partes[1])
        if partes[2] == "TOCADO":
            mio[p[0]][p[1]] = "X"
        else:
            mio[p[0]][p[1]] = "O"
        mostrar_disparo("Jugador 1", partes[1], partes[2])
        mi_turno = True
        red_turno()

    elif comando == "ERROR":                # ERROR|texto
        mensaje = partes[1]
        frase = ""
        color_mensaje = ROJO
        mi_turno = True
        red_turno()

    elif comando == "RESULTADO":            # RESULTADO|C4|AGUA|CONTINUA|ronda
        p = posicion(partes[1])
        if partes[2] == "TOCADO":
            rival[p[0]][p[1]] = "X"
        else:
            rival[p[0]][p[1]] = "O"
        mostrar_disparo("Tu disparo", partes[1], partes[2])
        if partes[3] == "CONTINUA":
            ronda = int(partes[4]) + 1
            mi_turno = False
            red_turno()
        else:
            red_final(partes[3])


def red_final(fin):
    global jugando_red
    jugando_red = False                     # ya no hay que revisar la red
    if fin == "EMPATE":
        texto = "Empate: ambos jugadores hundieron los 3 barcos en la ronda " + str(ronda) + "."
        color = AMARILLO
    elif fin == "GANA1":
        texto = "Ganador: Jugador 1"
        color = AZUL_J1
    else:
        texto = "Ganador: Jugador 2"
        color = NARANJA_J2
    borrar_pantalla()
    poner_texto(marco, texto, 40, color)
    poner_texto(marco, mensaje, 18, color_mensaje)
    zona = tk.Frame(marco, bg=FONDO)
    zona.pack(pady=10)
    lado1 = tk.Frame(zona, bg=FONDO)
    lado1.pack(side="left", padx=30)
    poner_texto(lado1, "Tu tablero", 16, color_de(yo))
    dibujar_tablero(lado1, mio, False, None)
    lado2 = tk.Frame(zona, bg=FONDO)
    lado2.pack(side="left", padx=30)
    poner_texto(lado2, "Tus disparos", 16, color_de(3 - yo))
    dibujar_tablero(lado2, rival, True, None)
    poner_boton("Volver al menú", pantalla_menu, AZUL_J1)


# ======================================================================
# PROGRAMA PRINCIPAL
# ======================================================================
ventana = tk.Tk()
ventana.title("Batalla Naval")
ventana.geometry("1150x800")
ventana.configure(bg=FONDO)
try:
    ventana.state("zoomed")         # maximizada en Windows
except tk.TclError:
    pass

marco = tk.Frame(ventana, bg=FONDO)
marco.pack(expand=True)

pantalla_menu()
ventana.mainloop()
cerrar_red()                        # al cerrar la ventana, cerrar también la conexión
