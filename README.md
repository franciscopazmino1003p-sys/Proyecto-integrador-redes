# Batalla Naval

Proyecto integrador de primer nivel · Lógica de Programación · UIDE · Paralelo 1 C

Juego por turnos para dos jugadores con modo local y, más adelante, modo multijugador cliente-servidor en red LAN.

Cada jugador tiene barcos escondidos en un tablero de casillas numeradas del 1 al 5. Por turnos eligen una casilla para atacar y el juego responde «¡TOCADO!» o «AGUA...». La partida termina cuando un jugador se queda sin barcos.

**Equipo:** Grupo de Batalla Naval

## Integrantes

- Valentina Montoya
- José Pazmiño
- Leslie Yanchapaxi

## Cómo ejecutarlo

Requiere Python 3. Desde la carpeta del repositorio:

```
python juego.py          (menú)
python game_logic.py     (validación de la jugada y fin de la partida)
```

En Mac o Linux se escribe `python3` en lugar de `python`.

## Estructura del repositorio

| Archivo | Qué hace | Estado |
|---|---|---|
| `juego.py` | Menú que se repite hasta «Salir» (parte de DF1) | Terminado |
| `game_logic.py` | Validación de la jugada (DF2) y fin de la partida (DF3) | Terminado |
| `server.py` | Comentario con lo que hará el servidor (Jugador 1) | Pendiente |
| `client.py` | Comentario con lo que hará el cliente (Jugador 2) | Pendiente |
| `diseno/` | Diagramas `.rap` de la Fase 2 | Subido |

## Del diseño al código

| Diagrama de la Fase 2 | Archivo y líneas | Qué cambió al traducirlo |
|---|---|---|
| DF1 Partida completa (solo el menú) | `juego.py`, líneas 7-19 | El Loop de RAPTOR, que termina cuando `opcion_menu = 2`, pasó a ser un `while opcion_menu != "2"`. Las dos decisiones del diagrama pasaron a ser un `if` / `elif` / `else`. La opción se guarda como texto para que el programa no se cierre con un error si el usuario escribe una letra. La opción «Jugar» por ahora solo muestra un mensaje. |
| DF2 Validación de la jugada | `game_logic.py`, líneas 13-30 (prueba en 53-57) | El Loop de RAPTOR (`valido = 1`) pasó a ser un `while valido == 0`. En RAPTOR las casillas atacadas se guardaban como dígitos de un número (`floor(atacadas_j1 / 10^(pos-1)) mod 10 = 1`); en Python usamos una lista y preguntamos `pos in atacadas`, que es más fácil de leer. También revisamos con `isdigit()` que el texto sea un número antes de convertirlo con `int()`. En el estado de ejemplo, la casilla 3 ya está atacada para poder probar la casilla repetida. |
| DF3 Fin de la partida | `game_logic.py`, líneas 37-45 (prueba en 60-67) | Las decisiones en cadena de RAPTOR pasaron a ser `if` / `elif` / `else` dentro de la función `fin_partida`, con los mismos cuatro resultados: empate, gana el Jugador 1, gana el Jugador 2 o la partida continúa. |

## Video explicativo

[Ver el video explicativo](https://drive.google.com/file/d/1pMfrG91GTYxjCOSwK-jKaQCn9X_SnovV/view?usp=sharing) (4 min 52 s): el menú, la validación con jugadas inválidas, el fin de la partida y cómo tradujimos el diagrama DF2 a código. Participan los tres integrantes.

## Licencia

Este proyecto se distribuye bajo la licencia MIT. El texto completo está en el archivo `LICENSE`.

## Declaración de autoría

Declaramos que el código de este repositorio fue escrito por los integrantes del equipo, salvo los recursos citados en la sección «Créditos».

## Créditos

| Recurso (código, librería, imagen…) | Autor o fuente | Dónde se usa | Licencia |
|---|---|---|---|
| Python 3 (solo la biblioteca estándar, sin librerías externas) | Python Software Foundation | Todo el proyecto | PSF License |
| RAPTOR (herramienta para los diagramas de flujo) | US Air Force Academy | Diagramas de `diseno/` | Uso libre (freeware) |

### Uso de IA

| Herramienta | Para qué la usamos | Qué revisamos o cambiamos nosotros |
|---|---|---|
| Claude (Anthropic) | Como apoyo para traducir los diagramas de RAPTOR a Python, organizar los archivos del repositorio y redactar este README. | Hicimos cambios en el código de Python y Claude nos corrigió algunos errores. Ejecutamos el código con jugadas inválidas (un número fuera de rango y una casilla ya atacada) y comprobamos que vuelva a pedir la jugada. Comparamos el código con nuestros diagramas de RAPTOR y ajustamos los mensajes. Probamos los 4 resultados de DF3 cambiando los valores de ejemplo. |
