from machine import Pin, PWM
import utime
import _thread
import network
import socket
from time import sleep

########## Configuración WiFi ##########
ssid = "Rosa"
password = "1234567890"
SERVER_IP = '172.21.205.117'
SERVER_PORT = 8001

#led indicadores
ritmo = Pin(0, Pin.OUT, value=0)
pedir_bip = [0]
#pines
buzzer = PWM(Pin(2))
data1 = Pin(16, Pin.OUT, value=0)
data2 = Pin(15, Pin.OUT, value=0)
clear = Pin(18, Pin.OUT, value=0)
clock2 = Pin(17, Pin.OUT, value=0)
clock1 = Pin(19, Pin.OUT, value=0)

#botones
start = Pin(28, Pin.IN, Pin.PULL_DOWN)
pincel = Pin(6, Pin.IN, Pin.PULL_DOWN)

#filas
f3 = Pin(1, Pin.OUT, value=0)
f2 = Pin(3, Pin.OUT, value=0)
f1 = Pin(5, Pin.OUT, value=0)

clear.value(1)

#posiciones
posiciones = {
    # Fila 1
    'A':(1,1), 'C':(2,1), 'E':(3,1), 'G':(4,1), 'I':(5,1),
    'K':(6,1), 'M':(7,1), 'O':(8,1), 'Q':(9,1), 'S':(10,1),
    'U':(11,1), 'W':(12,1), 'Y':(13,1),
    # Fila 2
    'B':(1,2), 'D':(2,2), 'F':(3,2), 'H':(4,2), 'J':(5,2),
    'L':(6,2), 'N':(7,2), 'P':(8,2), 'R':(9,2), 'T':(10,2),
    'V':(11,2), 'X':(12,2), 'Z':(13,2),
    # Fila 3
    '0':(1,3), '1':(2,3), '2':(3,3), '3':(4,3), '4':(5,3),
    '5':(6,3), '6':(7,3), '7':(8,3), '8':(9,3), '9':(10,3),
    '-':(11,3), '+':(12,3), ' ':(13, 3),
    }

def check():
    L = [1]*8
    f1.value(1)
    f2.value(1)
    f3.value(1)
    for i in L: 
       data2.value(i)
       clock2.value(1)
       utime.sleep_us(5)
       clock2.value(0)
 
def check2():
    L = [1]*8
    f1.value(1)
    f2.value(1)
    f3.value(1)
    for i in L: 
       data1.value(i)
       data2.value(i)
       clock1.value(1)
       clock2.value(1)
       utime.sleep_us(5)
       clock1.value(0)
       clock2.value(0)
    
def enviarlista1(num):
    L = [0]*8
    L[-num] = 1
    for i in L:
       data1.value(i)
       clock1.value(1)
       utime.sleep_us(5)
       clock1.value(0)

def enviarlista2(num):
    L = [0]*8
    L[-num] = 1
    for i in L:
       data2.value(i)
       clock2.value(1)
       utime.sleep_us(5)
       clock2.value(0)

def limpiar():
    f1.value(0)
    f2.value(0)
    f3.value(0)
    clear.value(0)
    utime.sleep_us(10)
    clear.value(1)

def rows(x):
    if x == 1:
        f1.value(1)
    if x == 2:
        f2.value(1)
    if x == 3:
        f3.value(1)

def mostrar_letra(x, y):
    limpiar()
    rows(y)
    x = x+3
    L = [0]*16
    L[-x]= 1
    L2 = L[:8]
    L1 = L[8:]
    L1 =  [0, 0, 0] + L1[:5]
    print(L2, L1)
    for i in L1: 
       data1.value(i)
       clock1.value(1)
       utime.sleep_us(5)
       clock1.value(0)
    for i in L2: 
       data2.value(i)
       clock2.value(1)
       utime.sleep_us(5)
       clock2.value(0)

def buzzerloop(bz, pc, st, pedir_bip):
    while True:
        if pc.value() == 1:
            bz.freq(294)
            bz.duty_u16(5000)
        else:
            bz.duty_u16(0)
        
        if st.value() == 1:
            utime.sleep_ms(50)
            if st.value() == 1:
                bz.freq(415)
                bz.duty_u16(5000)
                utime.sleep(0.1)
                bz.freq(523)
                utime.sleep(0.3)
                bz.duty_u16(0)
                utime.sleep(0.3)
        if pedir_bip[0]:
            bz.freq(262)
            bz.duty_u16(5000)
            utime.sleep(0.15)
            bz.duty_u16(0)
            pedir_bip[0] = 0
    
_thread.start_new_thread(buzzerloop, (buzzer, pincel, start, pedir_bip))

UNIDAD = 1

MORSE = {
    (1, 3):          'A',
    (3, 1, 1, 1):    'B',
    (3, 1, 3, 1):    'C',
    (3, 1, 1):       'D',
    (1,):            'E',
    (1, 1, 3, 1):    'F',
    (3, 3, 1):       'G',
    (1, 1, 1, 1):    'H',
    (1, 1):          'I',
    (1, 3, 3, 3):    'J',
    (3, 1, 3):       'K',
    (1, 3, 1, 1):    'L',
    (3, 3):          'M',
    (3, 1):          'N',
    (3, 3, 3):       'O',
    (1, 3, 3, 1):    'P',
    (3, 3, 1, 3):    'Q',
    (1, 3, 1):       'R',
    (1, 1, 1):       'S',
    (3,):            'T',
    (1, 1, 3):       'U',
    (1, 1, 1, 3):    'V',
    (1, 3, 3):       'W',
    (3, 1, 1, 3):    'X',
    (3, 1, 3, 3):    'Y',
    (3, 3, 1, 1):    'Z',
    (3, 3, 3, 3, 3): '0',
    (1, 3, 3, 3, 3): '1',
    (1, 1, 3, 3, 3): '2',
    (1, 1, 1, 3, 3): '3',
    (1, 1, 1, 1, 3): '4',
    (1, 1, 1, 1, 1): '5',
    (3, 1, 1, 1, 1): '6',
    (3, 3, 1, 1, 1): '7',
    (3, 3, 3, 1, 1): '8',
    (3, 3, 3, 3, 1): '9',
    (1, 3, 1, 3, 1): '+',
    (3, 1, 1, 1, 1, 3): '-',
}

########## Funciones WiFi ##########
def connectToWifi():
    try:
        wlan = network.WLAN(network.STA_IF)
        wlan.active(False)
        sleep(1)
        wlan.active(True)
        wlan.connect(ssid, password)
        while not wlan.isconnected():
            print('Esperando la conexion...')
            sleep(1)
        print('Conectado a la ip: ' + wlan.ifconfig()[0])
        sleep(2)
        pedir_bip[0] = 1
    except:
        print('Error de WiFi')

def enviarMensaje(mensaje):
    try:
        addr = socket.getaddrinfo(SERVER_IP, SERVER_PORT)[0][-1]
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.settimeout(10)
        client_socket.connect(addr)
        client_socket.sendall(mensaje.encode())
        respuesta = client_socket.recv(1024).decode()
        print("Respuesta del servidor:", respuesta)
        client_socket.close()
        print("Mensaje enviado:", mensaje)
    except Exception as e:
        print("Error al enviar:", e)

def Pedirfrase():
    try:
        addr = socket.getaddrinfo(SERVER_IP, SERVER_PORT)[0][-1]
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.settimeout(10)
        client_socket.connect(addr)
        client_socket.sendall("pedirfrase".encode())
        frase = client_socket.recv(1024).decode()
        client_socket.close()
        print("Frase recibida:", frase)
        return frase
    except Exception as e:
        print("Error al pedir frase:", e)
        return None

########## Funciones Morse ##########
def capturar():
    señal = []
    print("Presioná START para empezar...")
    while start.value() == 0:
        utime.sleep_ms(10)
    while start.value() == 1:
        utime.sleep_ms(10)
    print("Escribiendo...")

    while True:
        if start.value() == 1:
            print()
            ritmo.value(0)
            break

        v = pincel.value()
        señal.append(v)
        print(v, end="")
        
        ritmo.value(1)
        utime.sleep_ms(400)
        ritmo.value(0)
        utime.sleep_ms(500)
      
    return señal

def decodificar(señal):
    resultado = ""
    rachas_caracter = []
    i = 0

    while i < len(señal):
        valor = señal[i]
        racha = 0
        while i < len(señal) and señal[i] == valor:
            racha += 1
            i += 1

        if valor == 1:
            simbolo = 1 if racha <= UNIDAD * 2 else 3
            rachas_caracter.append(simbolo)
        else:
            if racha >= UNIDAD * 7:
                if rachas_caracter:
                    letra = MORSE.get(tuple(rachas_caracter), '?')
                    resultado += letra + " "
                    rachas_caracter = []
            elif racha >= UNIDAD * 3:
                if rachas_caracter:
                    letra = MORSE.get(tuple(rachas_caracter), '?')
                    resultado += letra
                    rachas_caracter = []

    if rachas_caracter:
        letra = MORSE.get(tuple(rachas_caracter), '?')
        resultado += letra

    return resultado

def escribir(frase_original):
    señal = capturar()
    texto = decodificar(señal)
    print("Señal cruda:", señal)
    print("Texto:", texto)
    enviarMensaje("RESPUESTA:" + texto)
    return texto

def buzsong():    
    for i in range(3):
        for i in [131, 247, 262, 131, 247, 208, 131, 208, 131, 208, 196, 131, 208, 175, 175, 175]:
            buzzer.freq(i)
            buzzer.duty_u16(50000)
            utime.sleep(0.2)
            buzzer.duty_u16(0)

def mostrar_frase(frase):
    for letra in frase:
        if letra == " ":
            limpiar()
            utime.sleep_ms(500)
            continue
        if letra in posiciones:
            global pedir_bip
            x, y = posiciones[letra]
            mostrar_letra(x, y)
            pedir_bip[0] = 1
            utime.sleep_ms(1600)
    limpiar()

########## Esperar botones simultáneos ##########
def esperar_replay():
    """Bloquea hasta que start y pincel se presionen al mismo tiempo."""
    print("Presioná START + PINCEL juntos para jugar de nuevo...")
    while True:
        if start.value() == 1 and pincel.value() == 1:
            # debounce mínimo
            utime.sleep_ms(50)
            if start.value() == 1 and pincel.value() == 1:
                print("Replay!")
                # esperar que suelten ambos antes de continuar
                while start.value() == 1 or pincel.value() == 1:
                    utime.sleep_ms(10)
                return
        utime.sleep_ms(20)

########## Main loop ##########
connectToWifi()
limpiar()

# Reintentar hasta obtener la frase
frase = None
while frase is None:
    frase = Pedirfrase()
    if frase is None:
        print("Reintentando en 3 segundos...")
        sleep(3)

while True:
    sleep(3)
    mostrar_frase(frase)
    escribir(frase)

    # Partida terminada — esperar que el jugador pida otra
    esperar_replay()

    # Pedir frase nueva y repetir
    frase = None
    while frase is None:
        frase = Pedirfrase()
        if frase is None:
            print("Reintentando en 3 segundos...")
            sleep(3)