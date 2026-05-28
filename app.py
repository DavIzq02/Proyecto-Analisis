import customtkinter as ctk
import psutil
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# =============================
# CONFIGURACIÓN VISUAL
# =============================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#2b2b2b"
BG_CELL = "#1e1e1e"
BG_HDR = "#3a3a5c"
BG_COEF = "#2a3a2a"

WHITE = "white"
BLUE = "#4a9eff"
ORANGE = "#ffaa44"
GREEN = "#66cc66"
RED = "#ff6b6b"

# =============================
# VENTANA PRINCIPAL
# =============================
app = ctk.CTk()
app.title("Interpolador Numérico CPU")
app.geometry("1200x980")

scrollable_frame = ctk.CTkScrollableFrame(app)
scrollable_frame.pack(fill="both", expand=True, padx=20, pady=20)

# =============================
# PANELES
# =============================
titulo_frame = ctk.CTkFrame(scrollable_frame)
titulo_frame.pack(fill="x", pady=10)

config_frame = ctk.CTkFrame(scrollable_frame)
config_frame.pack(fill="x", pady=10)

tabla_frame = ctk.CTkFrame(scrollable_frame)
tabla_frame.pack(fill="x", pady=10)

resultado_frame = ctk.CTkFrame(scrollable_frame)
resultado_frame.pack(fill="x", pady=10)

grafica_frame = ctk.CTkFrame(scrollable_frame)
grafica_frame.pack(fill="x", pady=10)

# Panel Newton
newton_titulo = ctk.CTkLabel(
    scrollable_frame,
    text="PROCEDIMIENTO — NEWTON (Diferencias Divididas)",
    font=("Arial", 16, "bold"),
    text_color=ORANGE
)
newton_titulo.pack(pady=(18, 2))

newton_frame = ctk.CTkFrame(scrollable_frame)
newton_frame.pack(fill="x", pady=6)

# Panel Lagrange
lagrange_titulo = ctk.CTkLabel(
    scrollable_frame,
    text="PROCEDIMIENTO — LAGRANGE",
    font=("Arial", 16, "bold"),
    text_color=GREEN
)
lagrange_titulo.pack(pady=(18, 2))

lagrange_frame = ctk.CTkFrame(scrollable_frame)
lagrange_frame.pack(fill="x", pady=6)

# =============================
# ESTADO GLOBAL
# =============================
datos_cpu = []
tiempo_actual = 0
max_muestras = 5

canvas = None
canvas_newton = None
canvas_lagrange = None

ejecutando = False
after_id = None

# =============================
# MATEMÁTICAS
# =============================
def tabla_diferencias_divididas(xd, yd):
    n = len(yd)

    T = [[None] * n for _ in range(n)]

    for i in range(n):
        T[i][0] = yd[i]

    for j in range(1, n):
        for i in range(j, n):
            T[i][j] = (
                (T[i][j - 1] - T[i - 1][j - 1])
                / (xd[i] - xd[i - j])
            )

    return T


def coef_newton(T):
    return [T[i][i] for i in range(len(T))]


def evaluar_newton(xd, coef, x):
    n = len(coef)

    result = coef[n - 1]

    for k in range(n - 2, -1, -1):
        result = result * (x - xd[k]) + coef[k]

    return result


def evaluar_lagrange(xd, yd, x):
    n = len(xd)

    total = 0.0
    Li_vals = []

    for i in range(n):

        li = 1.0

        for j in range(n):
            if j != i:
                li *= (x - xd[j]) / (xd[i] - xd[j])

        Li_vals.append(li)
        total += yd[i] * li

    return total, Li_vals

# =============================
# MONITOREO CPU
# =============================
def actualizar_cpu():
    global tiempo_actual, after_id

    if not ejecutando:
        return

    if len(datos_cpu) < max_muestras:

        uso = psutil.cpu_percent(interval=None)

        datos_cpu.append((tiempo_actual, uso))

        cpu_label.configure(
            text=f"Consumo actual CPU: {uso}%"
        )

        actualizar_tabla()

        tiempo_actual += 5

    if ejecutando and len(datos_cpu) < max_muestras:
        after_id = app.after(1000, actualizar_cpu)

    else:
        boton_iniciar.configure(
            state="disabled",
            text="Monitoreo completo ✓"
        )


def actualizar_tabla():

    texto = "Tiempo (s)\tCPU (%)\n"
    texto += "-" * 28 + "\n"

    for t, c in datos_cpu:
        texto += f"{t}\t\t{c}\n"

    tabla_label.configure(text=texto)


def iniciar_monitoreo():
    global ejecutando

    if not ejecutando:
        ejecutando = True
        actualizar_cpu()


def reiniciar():
    global datos_cpu
    global tiempo_actual
    global canvas
    global canvas_newton
    global canvas_lagrange
    global after_id
    global ejecutando

    ejecutando = False

    if after_id is not None:
        try:
            app.after_cancel(after_id)
        except Exception:
            pass

        after_id = None

    datos_cpu = []
    tiempo_actual = 0

    tabla_label.configure(text="")
    resultado_label.configure(text="")

    cpu_label.configure(
        text="Consumo actual CPU: 0%"
    )

    boton_iniciar.configure(
        state="normal",
        text="Iniciar monitoreo"
    )

    for cv in [canvas, canvas_newton, canvas_lagrange]:
        if cv:
            cv.get_tk_widget().destroy()

    canvas = None
    canvas_newton = None
    canvas_lagrange = None

# =============================
# GRÁFICA
# =============================
def graficar(xd, yd, x_interp, y_interp):
    global canvas

    if canvas:
        canvas.get_tk_widget().destroy()
        canvas = None

    fig, ax = plt.subplots(figsize=(10, 4))

    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG_CELL)

    ax.plot(
        xd,
        yd,
        marker="o",
        linewidth=2,
        color=BLUE,
        label="Datos capturados"
    )

    ax.scatter(
        [x_interp],
        [y_interp],
        s=160,
        zorder=5,
        color=RED,
        label=f"Interpolado ({x_interp}, {y_interp:.4f}%)"
    )

    ax.set_title(
        "Interpolación del Consumo CPU",
        color=WHITE
    )

    ax.set_xlabel("Tiempo (s)", color=WHITE)
    ax.set_ylabel("CPU (%)", color=WHITE)

    ax.tick_params(colors=WHITE)

    for sp in ax.spines.values():
        sp.set_edgecolor("#555")

    ax.grid(True, color="#444")

    ax.legend(
        facecolor="#333",
        labelcolor=WHITE
    )

    plt.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=grafica_frame)
    canvas.draw()

    canvas.get_tk_widget().pack(
        pady=8,
        fill="x"
    )

    plt.close(fig)

# =============================
# PROCEDIMIENTO NEWTON
# =============================
def mostrar_newton(xd, yd, T, coef, x, resultado):
    global canvas_newton

    if canvas_newton:
        canvas_newton.get_tk_widget().destroy()
        canvas_newton = None

    n = len(xd)

    fig_h = 8 + n * 1.8

    fig = plt.figure(figsize=(13, fig_h))
    fig.patch.set_facecolor(BG)

    gs = gridspec.GridSpec(
        4,
        1,
        figure=fig,
        height_ratios=[2.7, 1.4, 5.2, 0.7],
        hspace=0.35
    )

    # =============================
    # TABLA
    # =============================
    ax_t = fig.add_subplot(gs[0])

    ax_t.axis("off")
    ax_t.set_facecolor(BG)

    ax_t.text(
        0.5,
        1.02,
        "Tabla de Diferencias Divididas",
        fontsize=13,
        fontweight="bold",
        color=ORANGE,
        ha="center",
        transform=ax_t.transAxes
    )

    order_labels = ["f[xᵢ]"] + [f"Orden {k}" for k in range(1, n)]
    col_labels = ["xᵢ"] + order_labels

    cell_data = []

    for i in range(n):

        row = [str(xd[i])]

        for j in range(n):

            if T[i][j] is not None:
                row.append(f"{T[i][j]:.6f}")
            else:
                row.append("—")

        cell_data.append(row)

    tbl = ax_t.table(
        cellText=cell_data,
        colLabels=col_labels,
        cellLoc="center",
        loc="center",
        bbox=[0, 0, 1, 0.88]
    )

    tbl.auto_set_font_size(False)
    tbl.set_fontsize(10)

    for (r, c), cell in tbl.get_celld().items():

        if r == 0:
            cell.set_facecolor(BG_HDR)

        elif c > 0 and r > 0 and (r - 1) == (c - 1):
            cell.set_facecolor(BG_COEF)

        else:
            cell.set_facecolor(BG_CELL)

        cell.set_text_props(
            color=WHITE,
            fontfamily="monospace"
        )

        cell.set_edgecolor("#555")

    # =============================
    # POLINOMIO
    # =============================
    ax_s = fig.add_subplot(gs[1])

    ax_s.axis("off")
    ax_s.set_facecolor(BG)

    ax_s.text(
        0.5,
        0.92,
        "Polinomio de Newton",
        fontsize=13,
        fontweight="bold",
        color=ORANGE,
        ha="center",
        transform=ax_s.transAxes
    )

    latex_terms = [f"{coef[0]:.4f}"]

    for k in range(1, n):

        prod = "".join([
            f"(x-{xd[j]})"
            for j in range(k)
        ])

        signo = "+" if coef[k] >= 0 else "-"

        latex_terms.append(
            f" {signo} {abs(coef[k]):.6f}{prod}"
        )

    latex_poly = "".join(latex_terms)

    ax_s.text(
        0.5,
        0.40,
        rf"$P_{{{n-1}}}(x) = {latex_poly}$",
        fontsize=15,
        color=WHITE,
        ha="center",
        transform=ax_s.transAxes
    )

    # =============================
    # EVALUACIÓN PASO A PASO
    # =============================
    ax_e = fig.add_subplot(gs[2])

    ax_e.axis("off")
    ax_e.set_facecolor(BG)

    ax_e.text(
        0.5,
        0.98,
        f"Evaluación paso a paso en x = {x}",
        fontsize=13,
        fontweight="bold",
        color=ORANGE,
        ha="center",
        va="top",
        transform=ax_e.transAxes
    )

    b = coef[n - 1]

    # Más espacio inicial
    y_pos = 0.88

    # Primer coeficiente
    ax_e.text(
        0.05,
        y_pos,
        rf"$b_{{{n-1}}} = {coef[n-1]:.6f}$",
        fontsize=12,
        color=WHITE,
        va="top",
        transform=ax_e.transAxes
    )

    # Separación real entre bloques
    y_pos -= 0.16

    for k in range(n - 2, -1, -1):

        b_prev = b

        b = b * (x - xd[k]) + coef[k]

        # Texto separado manualmente
        linea1 = (
            rf"$b_{{{k}}} = "
            rf"b_{{{k+1}}}(x-{xd[k]}) + {coef[k]:.6f}$"
        )

        linea2 = (
            rf"$b_{{{k}}} = "
            rf"{b_prev:.6f}({x}-{xd[k]}) + {coef[k]:.6f}$"
        )

        linea3 = (
            rf"$b_{{{k}}} = {b:.6f}$"
        )

        ax_e.text(
            0.05,
            y_pos,
            linea1,
            fontsize=11,
            color=WHITE,
            va="top",
            transform=ax_e.transAxes
        )

        ax_e.text(
            0.05,
            y_pos - 0.07,
            linea2,
            fontsize=11,
            color=WHITE,
            va="top",
            transform=ax_e.transAxes
        )

        ax_e.text(
            0.05,
            y_pos - 0.14,
            linea3,
            fontsize=11,
            color=WHITE,
            va="top",
            transform=ax_e.transAxes
        )

        # MUCHÍSIMO más espacio vertical
        y_pos -= 0.24

    # Resultado final
    ax_e.text(
        0.5,
        0.02,
        rf"$P({x}) = {resultado:.6f}$",
        fontsize=15,
        color=GREEN,
        ha="center",
        fontweight="bold",
        transform=ax_e.transAxes
    )
    # =============================
    # RESULTADO FINAL
    # =============================
    ax_r = fig.add_subplot(gs[3])

    ax_r.axis("off")
    ax_r.set_facecolor(BG)

    ax_r.text(
        0.5,
        0.5,
        f"✔  P_Newton({x}) = {resultado:.6f} %",
        fontsize=13,
        fontweight="bold",
        color=GREEN,
        ha="center",
        transform=ax_r.transAxes
    )

    plt.tight_layout(pad=2.0)

    canvas_newton = FigureCanvasTkAgg(
        fig,
        master=newton_frame
    )

    canvas_newton.draw()

    canvas_newton.get_tk_widget().pack(
        pady=8,
        fill="x"
    )

    plt.close(fig)

# =============================
# PROCEDIMIENTO LAGRANGE
# =============================
def mostrar_lagrange(xd, yd, x, Li_vals, resultado):
    global canvas_lagrange

    if canvas_lagrange:
        canvas_lagrange.get_tk_widget().destroy()
        canvas_lagrange = None

    n = len(xd)

    fig_h = 2.6 + n * 1.8

    fig = plt.figure(figsize=(13, fig_h))
    fig.patch.set_facecolor(BG)

    gs = gridspec.GridSpec(
        n + 2,
        1,
        figure=fig,
        height_ratios=[1.8] * n + [1.5, 0.7],
        hspace=0.35
    )

    # =============================
    # BASES LAGRANGE
    # =============================
    for i in range(n):

        ax = fig.add_subplot(gs[i])

        ax.axis("off")
        ax.set_facecolor(BG)

        num = " ".join([
            f"(x-{xd[j]})"
            for j in range(n)
            if j != i
        ])

        den = " ".join([
            f"({xd[i]}-{xd[j]})"
            for j in range(n)
            if j != i
        ])

        latex = (
            rf"$L_{i}(x)=\frac{{{num}}}{{{den}}}$"
            + "\n"
            + rf"$L_{i}({x})={Li_vals[i]:.6f}$"
            + "\n"
            + rf"${yd[i]:.4f}\cdot {Li_vals[i]:.6f}={yd[i]*Li_vals[i]:.6f}$"
        )

        ax.text(
            0.03,
            0.92,
            latex,
            fontsize=13,
            color=WHITE,
            va="top",
            linespacing=1.5,
            transform=ax.transAxes
        )

    # =============================
    # ENSAMBLADO FINAL
    # =============================
    ax_p = fig.add_subplot(gs[n])

    ax_p.axis("off")
    ax_p.set_facecolor(BG)

    suma = " + ".join([
        f"{yd[i]:.2f}({Li_vals[i]:.4f})"
        for i in range(n)
    ])

    latex_final = (
        rf"$P({x})=\sum_{{i=0}}^{{{n-1}}} y_iL_i(x)$"
        + "\n"
        + rf"$P({x})={suma}$"
        + "\n"
        + rf"$P({x})={resultado:.6f}$"
    )

    ax_p.text(
        0.03,
        0.92,
        latex_final,
        fontsize=14,
        color=GREEN,
        va="top",
        linespacing=1.6,
        transform=ax_p.transAxes
    )

    # =============================
    # RESULTADO FINAL
    # =============================
    ax_r = fig.add_subplot(gs[n + 1])

    ax_r.axis("off")
    ax_r.set_facecolor(BG)

    ax_r.text(
        0.5,
        0.5,
        rf"$P_{{Lagrange}}({x})={resultado:.6f}\%$",
        fontsize=16,
        color=GREEN,
        ha="center"
    )

    plt.tight_layout(pad=2.0)

    canvas_lagrange = FigureCanvasTkAgg(
        fig,
        master=lagrange_frame
    )

    canvas_lagrange.draw()

    canvas_lagrange.get_tk_widget().pack(
        pady=8,
        fill="x"
    )

    plt.close(fig)

# =============================
# INTERPOLACIÓN
# =============================
def interpolar():

    try:

        x = float(entrada_x.get())

        if len(datos_cpu) < 2:

            resultado_label.configure(
                text="⚠ Capture al menos 2 muestras antes de interpolar."
            )

            return

        xd = [d[0] for d in datos_cpu]
        yd = [d[1] for d in datos_cpu]

        # Newton
        T = tabla_diferencias_divididas(xd, yd)
        coef = coef_newton(T)

        res_newton = evaluar_newton(
            xd,
            coef,
            x
        )

        # Lagrange
        res_lagrange, Li_vals = evaluar_lagrange(
            xd,
            yd,
            x
        )

        error = abs(res_newton - res_lagrange)

        resultado_label.configure(
            text=(
                f"  Newton   : {res_newton:.6f} %\n"
                f"  Lagrange : {res_lagrange:.6f} %\n"
                f"  |Error|  : {error:.10f}"
            )
        )

        graficar(xd, yd, x, res_newton)

        mostrar_newton(
            xd,
            yd,
            T,
            coef,
            x,
            res_newton
        )

        mostrar_lagrange(
            xd,
            yd,
            x,
            Li_vals,
            res_lagrange
        )

    except ValueError:

        resultado_label.configure(
            text="⚠ Ingrese un número válido."
        )

    except Exception as e:

        resultado_label.configure(
            text=f"Error: {e}"
        )

# =============================
# INTERFAZ
# =============================
ctk.CTkLabel(
    titulo_frame,
    text="INTERPOLADOR NUMÉRICO DE CONSUMO CPU",
    font=("Arial", 26, "bold")
).pack(pady=16)

cpu_label = ctk.CTkLabel(
    config_frame,
    text="Consumo actual CPU: 0%",
    font=("Arial", 18)
)

cpu_label.pack(pady=8)

boton_iniciar = ctk.CTkButton(
    config_frame,
    text="Iniciar monitoreo",
    command=iniciar_monitoreo
)

boton_iniciar.pack(pady=5)

ctk.CTkButton(
    config_frame,
    text="Reiniciar",
    command=reiniciar
).pack(pady=5)

entrada_x = ctk.CTkEntry(
    config_frame,
    placeholder_text="Ingrese tiempo a interpolar (segundos)"
)

entrada_x.pack(pady=10)

ctk.CTkButton(
    config_frame,
    text="Interpolar",
    command=interpolar
).pack(pady=8)

tabla_label = ctk.CTkLabel(
    tabla_frame,
    text="",
    font=("Consolas", 15),
    justify="left"
)

tabla_label.pack(pady=16)

resultado_label = ctk.CTkLabel(
    resultado_frame,
    text="",
    font=("Consolas", 14),
    justify="left",
    anchor="w"
)

resultado_label.pack(
    padx=20,
    pady=16
)

# =============================
# CIERRE LIMPIO
# =============================
def cerrar_app():
    global ejecutando
    global after_id

    ejecutando = False

    if after_id is not None:

        try:
            app.after_cancel(after_id)

        except Exception:
            pass

        after_id = None

    plt.close("all")
    app.destroy()

app.protocol(
    "WM_DELETE_WINDOW",
    cerrar_app
)

app.mainloop()