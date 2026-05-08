import socket
import random
#lista de 10 frases
frases = [
    "SOS", 
    "SI", 
    "NO", 
    "46 Y 2", 
    "-MAL",
    "+BIEN",
    "ALVARO SOJO",
    "PYTHON",
    "PIPICO",
    "BABI"

]


       
server_address = ('10.150.37.117', 8001)  # Dirección IP y puerto del server
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # crea el socket 

try:   
    server_socket.bind(server_address) # Enlazar el socket al servidor
    server_socket.listen(1)  # Conexiones entrantes (solo es la raspy)
    print("Servidor iniciado. Escuchando en {}:{}".format(*server_address))

except OSError as e:
    print("Error al iniciar el servidor:", e)
    exit()
frase_actual = ""

def handle_connection(client_socket): # Acá se maneja la conexión ya establecida
    global frase_actual
    try:
        print("Conexion establecida desde {}".format(client_socket.getpeername()))
        while True:
            data = client_socket.recv(1024) #1024 son la cantidad de bytes que recibe a la vez
            if not data:
                print("Cliente {} desconectado.".format(client_socket.getpeername()))
                break

            mensaje = data.decode()
            print("Mensaje recibido:", mensaje)

            

            if mensaje == "pedirfrase":
                frase_actual = random.choice(frases)#
                print("Enviando frase:", frase_actual)
                client_socket.sendall(frase_actual.encode()) # Codifica la respuesta a bytes y la envía
           

            elif mensaje.startswith("RESPUESTA:", ):
                respuesta = mensaje.split(":")[1]
                puntaje = calcular(frase_actual, respuesta)
                print(F"Frase: {frase_actual} | respuesta:{respuesta} | puntaje:{puntaje}")
                client_socket.sendall(f"tu puntaje fue:{puntaje}".encode())
            # ##############################################################################

    except ConnectionError as e:
        print("Error de conexión con el cliente:", e)
    finally:
        client_socket.close()

def calcular(original, respuesta):
    correctas = sum(1 for a, b in zip(original, respuesta) if a == b)
    return round((correctas / len(original))*10)


while True:
    try:
        print("Esperando conexiones entrantes...")
        client_socket, client_address = server_socket.accept()
        print("aceptada")
        handle_connection(client_socket)
    except KeyboardInterrupt:
        print("Servidor detenido por el usuario")
        break
    except Exception as e:
        print("Error durante la aceptación de conexiones:", e)
