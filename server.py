import socket
import random
import threading
import tkinter as tk
from tkinter import font as tkfont
import time
 
# ─────────────────────────────────────────────
#  FRASES
# ─────────────────────────────────────────────
frases = [
    "SOS",
    "SI",
    "NO",
    "MI CASA",
    "PICOW", 
    "QUEQUE",
]
 
# ─────────────────────────────────────────────
#  ESTADO GLOBAL (compartido server ↔ GUI)
# ─────────────────────────────────────────────
estado = {
    "frase_actual": "",
    "puntaje_pico": None,
    "puntaje_pc":   None,
    "modo": "espera",   # espera | pico_jugando | pc_jugando | resultado
    "respuesta_pico": "",
    "respuesta_pc":   "",
    "modo_juego": "2jugadores",  # "1jugador" | "2jugadores"
}
estado_lock = threading.Lock()
 
# ─────────────────────────────────────────────
#  TIMING MORSE (igual que la maqueta)
# ─────────────────────────────────────────────
UNIDAD_MS = 900   # duración de 1 tick
PULSO_ON  = 400   # ms que el LED está encendido por tick
 
MORSE_INV = {
    'A': (1,3),         'B': (3,1,1,1),     'C': (3,1,3,1),
    'D': (3,1,1),       'E': (1,),           'F': (1,1,3,1),
    'G': (3,3,1),       'H': (1,1,1,1),     'I': (1,1),
    'J': (1,3,3,3),     'K': (3,1,3),       'L': (1,3,1,1),
    'M': (3,3),         'N': (3,1),          'O': (3,3,3),
    'P': (1,3,3,1),     'Q': (3,3,1,3),     'R': (1,3,1),
    'S': (1,1,1),       'T': (3,),           'U': (1,1,3),
    'V': (1,1,1,3),     'W': (1,3,3),       'X': (3,1,1,3),
    'Y': (3,1,3,3),     'Z': (3,3,1,1),
    '0': (3,3,3,3,3),   '1': (1,3,3,3,3),   '2': (1,1,3,3,3),
    '3': (1,1,1,3,3),   '4': (1,1,1,1,3),   '5': (1,1,1,1,1),
    '6': (3,1,1,1,1),   '7': (3,3,1,1,1),   '8': (3,3,3,1,1),
    '9': (3,3,3,3,1),   '+': (1,3,1,3,1),   '-': (3,1,1,1,1,3),
}
MORSE_DECODE = {v: k for k, v in MORSE_INV.items()}
 
# ─────────────────────────────────────────────
#  LÓGICA SERVIDOR
# ─────────────────────────────────────────────
server_socket = None
 
def calcular(original, respuesta):
    original  = original.strip()
    respuesta = respuesta.strip()
    if len(original) == 0:
        return 0
    correctas = sum(1 for a, b in zip(original, respuesta) if a == b)
    return round((correctas / len(original)) * 10)

 
def handle_connection(client_socket):
    try:
        gui_log("Conexión desde {}".format(client_socket.getpeername()))
        while True:
            data = client_socket.recv(1024)
            if not data:
                gui_log("Cliente desconectado.")
                break
            mensaje = data.decode()
            gui_log("Recibido: " + mensaje)
 
            if mensaje == "pedirfrase":
                with estado_lock:
                    frase = random.choice(frases)
                    estado["frase_actual"]   = frase
                    estado["puntaje_pico"]   = None
                    estado["puntaje_pc"]     = None
                    estado["respuesta_pico"] = ""
                    estado["respuesta_pc"]   = ""
                    estado["modo"] = "pico_jugando"
                client_socket.sendall(frase.encode())
                gui_bridge("pico_jugando")
 
            elif mensaje.startswith("RESPUESTA:"):
                respuesta = mensaje.split(":", 1)[1]
                with estado_lock:
                    frase      = estado["frase_actual"]
                    puntaje    = calcular(frase, respuesta)
                    estado["puntaje_pico"]   = puntaje
                    estado["respuesta_pico"] = respuesta
                    modo_juego = estado["modo_juego"]
 
                client_socket.sendall(f"tu puntaje fue:{puntaje}".encode())
                gui_bridge("puntaje_pico", puntaje, respuesta)
 
                if modo_juego == "2jugadores":
                    with estado_lock:
                        estado["modo"] = "pc_jugando"
                    gui_bridge("pc_jugando")
                else:
                    with estado_lock:
                        estado["modo"] = "resultado"
                    gui_bridge("resultado_1jugador")
 
    except ConnectionError as e:
        gui_log("Error de conexión: " + str(e))
    finally:
        client_socket.close()
 
def iniciar_servidor():
    global server_socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server_socket.bind(('0.0.0.0', 8001))
        server_socket.listen(1)
        gui_log("Servidor iniciado en 0.0.0.0:8001")
    except OSError as e:
        gui_log("Error al iniciar servidor: " + str(e))
        return
 
    while True:
        try:
            gui_log("Esperando conexión de la Pico...")
            client_sock, _ = server_socket.accept()
            time.sleep(0.1)
            handle_connection(client_sock)
        except Exception as e:
            gui_log("Error: " + str(e))
            break
 
# ─────────────────────────────────────────────
#  GUI  — tema rojo, layout simplificado
# ─────────────────────────────────────────────
 
BG       = "#0a0a0a"   # fondo general
RED      = "#cc2200"   # acento principal (pico)
RED_DIM  = "#661100"   # rojo apagado / respuestas
ORANGE   = "#ff4400"   # acento PC
ORANGE_D = "#882200"
WHITE    = "#e0e0e0"
DIM      = "#444444"
LOG_FG   = "#336633"
 
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Morse Game")
        self.configure(bg=BG)
        self.resizable(False, False)
 
        # fuentes
        self.fn_title = tkfont.Font(family="Courier", size=18, weight="bold")
        self.fn_big   = tkfont.Font(family="Courier", size=36, weight="bold")
        self.fn_med   = tkfont.Font(family="Courier", size=12)
        self.fn_small = tkfont.Font(family="Courier", size=10)
        self.fn_log   = tkfont.Font(family="Courier", size=9)
 
        # estado morse
        self.morse_señal   = []
        self.space_pressed = False
        self.enter_active  = False
        self.ritmo_job     = None
        self.texto_pc      = ""
 
        self._build_ui()
        self._bind_keys()
 
        threading.Thread(target=iniciar_servidor, daemon=True).start()
 
    # ─────────── BUILD UI ───────────
    def _build_ui(self):
        P = dict(padx=16, pady=4)
 
        # título
        tk.Label(self, text="MORSE GAME", font=self.fn_title,
                 bg=BG, fg=RED).pack(pady=(12, 2))
 
        # selector de modo
        frame_modo = tk.Frame(self, bg=BG)
        frame_modo.pack(pady=(0, 4))
        tk.Label(frame_modo, text="MODO:", font=self.fn_small,
                 bg=BG, fg=DIM).pack(side="left", padx=6)
        self.modo_var = tk.StringVar(value="2jugadores")
        tk.Radiobutton(frame_modo, text="1 Jugador",
                       variable=self.modo_var, value="1jugador",
                       command=self._cambiar_modo,
                       bg=BG, fg=WHITE, selectcolor=BG,
                       activebackground=BG,
                       font=self.fn_small).pack(side="left", padx=8)
        tk.Radiobutton(frame_modo, text="2 Jugadores",
                       variable=self.modo_var, value="2jugadores",
                       command=self._cambiar_modo,
                       bg=BG, fg=WHITE, selectcolor=BG,
                       activebackground=BG,
                       font=self.fn_small).pack(side="left", padx=8)
 
        tk.Frame(self, bg=DIM, height=1, width=680).pack(pady=4)
 
        # frase objetivo
        tk.Label(self, text="FRASE", font=self.fn_small,
                 bg=BG, fg=DIM).pack()
        self.lbl_frase = tk.Label(self, text="— esperando —", font=self.fn_big,
                                   bg=BG, fg=WHITE, wraplength=680)
        self.lbl_frase.pack(**P)
 
        tk.Frame(self, bg=DIM, height=1, width=680).pack(pady=4)
 
        # puntajes
        frame_pts = tk.Frame(self, bg=BG)
        frame_pts.pack(**P)
 
        tk.Label(frame_pts, text="PICO", font=self.fn_small,
                 bg=BG, fg=RED).grid(row=0, column=0, padx=40)
        self.lbl_puntaje_pico = tk.Label(frame_pts, text="—", font=self.fn_big,
                                          bg=BG, fg=RED)
        self.lbl_puntaje_pico.grid(row=1, column=0, padx=40)
        self.lbl_resp_pico = tk.Label(frame_pts, text="", font=self.fn_small,
                                       bg=BG, fg=RED_DIM)
        self.lbl_resp_pico.grid(row=2, column=0, padx=40)
 
        self.lbl_vs = tk.Label(frame_pts, text="VS", font=self.fn_title,
                                bg=BG, fg=DIM)
        self.lbl_vs.grid(row=1, column=1, padx=30)
 
        tk.Label(frame_pts, text="PC", font=self.fn_small,
                 bg=BG, fg=ORANGE).grid(row=0, column=2, padx=40)
        self.lbl_puntaje_pc = tk.Label(frame_pts, text="—", font=self.fn_big,
                                        bg=BG, fg=ORANGE)
        self.lbl_puntaje_pc.grid(row=1, column=2, padx=40)
        self.lbl_resp_pc = tk.Label(frame_pts, text="", font=self.fn_small,
                                     bg=BG, fg=ORANGE_D)
        self.lbl_resp_pc.grid(row=2, column=2, padx=40)
 
        tk.Frame(self, bg=DIM, height=1, width=680).pack(pady=4)
 
        # zona morse PC
        tk.Label(self, text="TU TURNO — MORSE",
                 font=self.fn_small, bg=BG, fg=DIM).pack()
        self.lbl_texto_pc = tk.Label(self, text="", font=self.fn_big,
                                      bg=BG, fg=ORANGE, wraplength=680)
        self.lbl_texto_pc.pack(**P)
        self.lbl_señal = tk.Label(self, text="", font=self.fn_med,
                                   bg=BG, fg=ORANGE_D)
        self.lbl_señal.pack()
 
        # LED ritmo — cuadrado
        frame_led = tk.Frame(self, bg=BG)
        frame_led.pack(pady=4)
        tk.Label(frame_led, text="RITMO", font=self.fn_small,
                 bg=BG, fg=DIM).pack(side="left", padx=8)
        self.canvas_led = tk.Canvas(frame_led, width=24, height=24,
                                     bg=BG, highlightthickness=0)
        self.canvas_led.pack(side="left")
        self.led_rect = self.canvas_led.create_rectangle(2, 2, 22, 22,
                                                          fill="#1a0000", outline=DIM)
 
        # instrucciones compactas
        tk.Label(self,
                 text="ENTER = iniciar/terminar    ESPACIO = pincel\n"
                      "tap=punto  mantener 3t=raya  soltar 3t=letra  soltar 7t=espacio",
                 font=self.fn_log, bg=BG, fg="#333333",
                 justify="center").pack(pady=(2, 4))
 
        # resultado
        self.lbl_resultado = tk.Label(self, text="", font=self.fn_title,
                                       bg=BG, fg="#ffcc00")
        self.lbl_resultado.pack(pady=2)
 
        # estado
        self.lbl_modo = tk.Label(self, text="ESPERANDO PICO",
                                  font=self.fn_small, bg=BG, fg=DIM)
        self.lbl_modo.pack()
 
        tk.Frame(self, bg=DIM, height=1, width=680).pack(pady=4)
 
        # log
        self.txt_log = tk.Text(self, height=5, bg="#080808", fg=LOG_FG,
                                font=self.fn_log, state="disabled",
                                relief="flat", bd=0)
        self.txt_log.pack(fill="x", padx=16, pady=(0, 10))
 
        self._cambiar_modo()
 
    # ─────────── MODO ───────────
    def _cambiar_modo(self):
        modo = self.modo_var.get()
        with estado_lock:
            estado["modo_juego"] = modo
        if modo == "1jugador":
            self.lbl_vs.grid_remove()
            self.lbl_puntaje_pc.grid_remove()
            self.lbl_resp_pc.grid_remove()
        else:
            self.lbl_vs.grid()
            self.lbl_puntaje_pc.grid()
            self.lbl_resp_pc.grid()
        self._log("Modo: " + ("1 jugador" if modo == "1jugador" else "2 jugadores"))
 
    # ─────────── TECLADO ───────────
    def _bind_keys(self):
        self.bind("<space>",            self._space_press)
        self.bind("<KeyRelease-space>", self._space_release)
        self.bind("<Return>",           self._enter_press)
 
    def _space_press(self, event):
        self.space_pressed = True
 
    def _space_release(self, event):
        self.space_pressed = False
 
    def _enter_press(self, event):
        with estado_lock:
            modo = estado["modo"]
        if modo != "pc_jugando":
            return
 
        if not self.enter_active:
            # INICIAR
            self.enter_active  = True
            self.morse_señal   = []
            self.texto_pc      = ""
            self.space_pressed = False
            self.lbl_texto_pc.config(text="")
            self.lbl_señal.config(text="")
            self._log("▶ Sesión iniciada — ENTER para terminar")
            self._tick_ritmo()
        else:
            # TERMINAR
            self.enter_active = False
            self._detener_ritmo()
            self._finalizar_texto()
            self._enviar_resultado_pc()
 
    # ─────────── RITMO / LED ───────────
    def _tick_ritmo(self):
        if not self.enter_active:
            return
        self.canvas_led.itemconfig(self.led_rect, fill=RED)
        self.after(PULSO_ON, self._led_off)
        self.morse_señal.append(1 if self.space_pressed else 0)
        self._actualizar_visual()
        self.ritmo_job = self.after(UNIDAD_MS, self._tick_ritmo)
 
    def _led_off(self):
        self.canvas_led.itemconfig(self.led_rect, fill="#1a0000")
 
    def _detener_ritmo(self):
        if self.ritmo_job:
            self.after_cancel(self.ritmo_job)
            self.ritmo_job = None
        self.canvas_led.itemconfig(self.led_rect, fill="#1a0000")
 
    # ─────────── DECODIFICACIÓN ───────────
    def _actualizar_visual(self):
        señal = self.morse_señal
        vis = ""
        rachas_char = []
        texto = ""
        i = 0
 
        while i < len(señal):
            val = señal[i]
            racha = 0
            while i < len(señal) and señal[i] == val:
                racha += 1
                i += 1
 
            if val == 1:
                simbolo = 1 if racha <= 2 else 3
                rachas_char.append(simbolo)
                vis += "—" if simbolo == 3 else "·"
            else:
                if racha >= 7:
                    if rachas_char:
                        texto += MORSE_DECODE.get(tuple(rachas_char), '?') + " "
                        rachas_char = []
                    vis += "   "
                elif racha >= 3:
                    if rachas_char:
                        texto += MORSE_DECODE.get(tuple(rachas_char), '?')
                        rachas_char = []
                    vis += " "
 
        if rachas_char:
            vis += " [" + MORSE_DECODE.get(tuple(rachas_char), '?') + "?]"
 
        self.lbl_señal.config(text=vis)
        self.lbl_texto_pc.config(text=texto)
 
    def _finalizar_texto(self):
        señal = self.morse_señal
        rachas_char = []
        texto = ""
        i = 0
 
        while i < len(señal):
            val = señal[i]
            racha = 0
            while i < len(señal) and señal[i] == val:
                racha += 1
                i += 1
 
            if val == 1:
                rachas_char.append(1 if racha <= 2 else 3)
            else:
                if racha >= 7:
                    if rachas_char:
                        texto += MORSE_DECODE.get(tuple(rachas_char), '?') + " "
                        rachas_char = []
                elif racha >= 3:
                    if rachas_char:
                        texto += MORSE_DECODE.get(tuple(rachas_char), '?')
                        rachas_char = []
 
        if rachas_char:
            texto += MORSE_DECODE.get(tuple(rachas_char), '?')
 
        self.texto_pc = texto
        self.lbl_texto_pc.config(text=texto)
        self.lbl_señal.config(text="")
 
    def _enviar_resultado_pc(self):
        with estado_lock:
            frase   = estado["frase_actual"]
            puntaje = calcular(frase, self.texto_pc)
            estado["puntaje_pc"]   = puntaje
            estado["respuesta_pc"] = self.texto_pc
            estado["modo"] = "resultado"
 
        self.lbl_puntaje_pc.config(text=str(puntaje))
        self.lbl_resp_pc.config(text=self.texto_pc)
        self._log(f"PC: '{self.texto_pc}' → {puntaje}/10")
        self._mostrar_resultado()
 
    # ─────────── RESULTADO ───────────
    def _mostrar_resultado(self):
        with estado_lock:
            pp         = estado["puntaje_pico"]
            pc         = estado["puntaje_pc"]
            modo_juego = estado["modo_juego"]
 
        if modo_juego == "1jugador":
            self.lbl_resultado.config(text=f"PICO ANOTÓ {pp}/10", fg=RED)
        else:
            if pp is None or pc is None:
                return
            if pp > pc:
                self.lbl_resultado.config(text="GANA LA PICO", fg=RED)
            elif pc > pp:
                self.lbl_resultado.config(text="GANA LA PC",   fg=ORANGE)
            else:
                self.lbl_resultado.config(text="EMPATE",        fg="#ffcc00")
 
        self.lbl_modo.config(text="PARTIDA TERMINADA", fg=DIM)
 
    # ─────────── BRIDGE DESDE SERVIDOR ───────────
    def on_bridge(self, evento, *args):
        if evento == "pico_jugando":
            with estado_lock:
                frase = estado["frase_actual"]
            self.lbl_resultado.config(text="")
            self.lbl_puntaje_pico.config(text="—")
            self.lbl_puntaje_pc.config(text="—")
            self.lbl_resp_pico.config(text="")
            self.lbl_resp_pc.config(text="")
            self.lbl_texto_pc.config(text="")
            self.lbl_señal.config(text="")
            self.lbl_modo.config(text="PICO JUGANDO...", fg=RED)
            self._mostrar_frase_letra_a_letra(frase)
 
        elif evento == "puntaje_pico":
            puntaje, respuesta = args
            self.lbl_puntaje_pico.config(text=str(puntaje))
            self.lbl_resp_pico.config(text=respuesta)
 
        elif evento == "pc_jugando":
            self.lbl_modo.config(
                text="TU TURNO — presioná ENTER para empezar",
                fg=ORANGE)
 
        elif evento == "resultado_1jugador":
            self._mostrar_resultado()
            self.lbl_modo.config(text="PARTIDA TERMINADA", fg=DIM)
 
    def _log(self, msg):
        self.txt_log.config(state="normal")
        self.txt_log.insert("end", msg + "\n")
        self.txt_log.see("end")
        self.txt_log.config(state="disabled")
 
    # ─────────── FRASE LETRA A LETRA ───────────
    def _mostrar_frase_letra_a_letra(self, frase):
        self.lbl_frase.config(text="")
        self._siguiente_letra(frase, 0)
 
    def _siguiente_letra(self, frase, i):
        if i >= len(frase):
            return
        self.lbl_frase.config(text=self.lbl_frase.cget("text") + frase[i])
        self.after(300, lambda: self._siguiente_letra(frase, i + 1))
 
 
# ─────────────────────────────────────────────
#  PUENTE HILO SERVIDOR → GUI (thread-safe)
# ─────────────────────────────────────────────
app: App = None
 
def gui_log(msg):
    if app:
        app.after(0, lambda m=msg: app._log(m))
 
def gui_bridge(evento, *args):
    if app:
        app.after(0, lambda e=evento, a=args: app.on_bridge(e, *a))
 
 
# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.mainloop()
 