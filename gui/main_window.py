import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import skfuzzy as fuzz
from fuzzy_logic.controller import FuzzySpeedController

class FuzzyControlGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Control de Velocidad - Vehículo Autónomo 🤖")
        self.root.geometry("1600x1000")
        
        self.fuzzy_controller = FuzzySpeedController()
        self.last_action = 0.0
        
        self.create_widgets()
        
    def create_widgets(self):
        """Crear los widgets de la interfaz."""
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        main_frame.columnconfigure(0, weight=0)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)

        left_frame = ttk.Frame(main_frame, width=400)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_frame.grid_propagate(False) 

        self.graph_frame = ttk.LabelFrame(main_frame, text="Visualización del Sistema de Control")
        self.graph_frame.grid(row=0, column=1, sticky="nsew")

        control_frame = ttk.LabelFrame(left_frame, text="Parámetros de la Conducción")
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(control_frame, text="Diferencia de Velocidad (km/h):").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.error_var = tk.DoubleVar(value=0.0)
        error_scale = ttk.Scale(control_frame, from_=-50, to=50, variable=self.error_var, orient=tk.HORIZONTAL, length=200, command=self.update_output)
        error_scale.grid(row=0, column=1, padx=5, pady=5)
        self.error_label = ttk.Label(control_frame, text="0.0")
        self.error_label.grid(row=0, column=2, padx=5, pady=5)
        
        ttk.Label(control_frame, text="Tendencia de la Velocidad (km/h/s):").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.cambio_var = tk.DoubleVar(value=0.0)
        cambio_scale = ttk.Scale(control_frame, from_=-20, to=20, variable=self.cambio_var, orient=tk.HORIZONTAL, length=200, command=self.update_output)
        cambio_scale.grid(row=1, column=1, padx=5, pady=5)
        self.cambio_label = ttk.Label(control_frame, text="0.0")
        self.cambio_label.grid(row=1, column=2, padx=5, pady=5)
        

        ttk.Label(control_frame, text="Decisión del Sistema:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.resumen_label = ttk.Label(control_frame, text="", font=("Arial", 10, "italic"), wraplength=350, justify=tk.LEFT)
        self.resumen_label.grid(row=3, column=0, columnspan=3, padx=5, pady=5, sticky=tk.W)
        
        ttk.Label(control_frame, text="Acción de Control:").grid(row=4, column=0, padx=5, pady=5, sticky=tk.W)
        self.resultado_label = ttk.Label(control_frame, text="0.0", font=("Arial", 12, "bold"))
        self.resultado_label.grid(row=4, column=1, columnspan=2, padx=5, pady=5, sticky=tk.W)

        self.action_bar = ttk.Progressbar(control_frame, orient=tk.HORIZONTAL, length=200, mode='determinate')
        self.action_bar.grid(row=5, column=0, columnspan=3, padx=5, pady=5)

        rules_frame = ttk.LabelFrame(left_frame, text="Reglas Aplicadas (Análisis de la Decisión)")
        rules_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
     
        self.rules_text = ttk.Label(rules_frame, text="", font=("Courier", 9), justify=tk.LEFT, anchor=tk.NW, wraplength=380)
        self.rules_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        ttk.Button(left_frame, text="Mostrar Funciones de Membresía", command=self.show_membership_functions).pack(pady=10)
        
        self.update_output()
        
    def get_action_description(self, accion):
        """Devuelve una descripción legible de la acción."""
        if accion < -30: return "Frenar"
        if accion < -10: return "Frenar Suave"
        if accion < 10: return "Mantener"
        if accion < 30: return "Acelerar Suave"
        return "Acelerar"

    def get_summary_text(self, error_val, cambio_val):
        """Genera un resumen"""
        error_terms = self.fuzzy_controller.error_velocidad.terms
        cambio_terms = self.fuzzy_controller.cambio_error.terms
        
        main_error_term = max(error_terms, key=lambda term: fuzz.interp_membership(self.fuzzy_controller.error_velocidad.universe, error_terms[term].mf, error_val))
        main_cambio_term = max(cambio_terms, key=lambda term: fuzz.interp_membership(self.fuzzy_controller.cambio_error.universe, cambio_terms[term].mf, cambio_val))
        
        if main_error_term == 'ideal' and main_cambio_term == 'sin_cambio':
            return "La velocidad actual está en el objetivo y se mantiene estable."
        
        action_desc = self.get_action_description(self.last_action)
        
        summary = f"El sistema ha decidido **{action_desc}**.\n"
        
        if 'lento' in main_error_term:
            summary += "Esto se debe a que la velocidad actual es **inferior** a la deseada"
        elif 'rapido' in main_error_term:
            summary += "Esto se debe a que la velocidad actual es **superior** a la deseada"
        else:
            summary += "Esto se debe a que la velocidad actual está **cerca** del objetivo"

        if 'reduciendo' in main_cambio_term:
            summary += " y la diferencia se está **reduciendo**."
        elif 'aumentando' in main_cambio_term:
            summary += " y la diferencia se está **ampliando**."
        else:
            summary += " y la diferencia se mantiene **constante**."
        
        return summary
        
    def update_output(self, *args):
        """Actualizar la salida cuando cambian los parámetros."""
        error = self.error_var.get()
        cambio = self.cambio_var.get()
        
        self.error_label.config(text=f"{error:.1f}")
        self.cambio_label.config(text=f"{cambio:.1f}")
        
        accion = self.fuzzy_controller.calculate_control_action(error, cambio)
        self.last_action = accion
        
        action_text = self.get_action_description(accion)
        self.resultado_label.config(text=f"{accion:.1f} ({action_text})")
        
        progress_value = (accion + 100) / 2
        self.action_bar['value'] = progress_value
        
        self.resumen_label.config(text=self.get_summary_text(error, cambio))
        
        self.update_rules_display()
        
    def update_rules_display(self):
        """Actualizar la visualización de las reglas aplicadas."""
        rules_display_text = ""
        
        if not self.fuzzy_controller.applied_rules:
            rules_display_text = "No se aplicaron reglas significativas para estos valores.\n"
        else:
            rules_display_text += f"REGLAS ACTIVADAS (Total: {len(self.fuzzy_controller.applied_rules)})"
            rules_display_text += "=" * 50 + "\n\n"
            
            for rule in self.fuzzy_controller.applied_rules:
                activation_percent = rule['activation'] * 100
                rules_display_text += f"REGLA #{rule['rule_number']} (Activación: {activation_percent:.1f}%)\n"
        
        self.rules_text.config(text=rules_display_text)
        
    def show_membership_functions(self):
        for widget in self.graph_frame.winfo_children():
            widget.destroy()

        fig, axes = plt.subplots(3, 1, figsize=(8, 12))
        plt.subplots_adjust(hspace=0.6, left=0.1, right=0.95, top=0.92, bottom=0.08)
    
        # Gráfica 1: Diferencia de Velocidad
        ax1 = axes[0]
        ax1.set_title('Diferencia de Velocidad', fontsize=8, fontweight='bold')
        # ax1.set_xlabel('Diferencia (km/h)', fontsize=6)
        # ax1.set_ylabel('Grado de Membresía', fontsize=6)
        error_universe = self.fuzzy_controller.error_velocidad.universe
        error_val = self.error_var.get()
        
        for label, mf in self.fuzzy_controller.error_velocidad.terms.items():
            ax1.plot(error_universe, mf.mf, label=label.replace('_', ' ').capitalize(), linewidth=2)
        
        ax1.axvline(error_val, color='black', linestyle='--', linewidth=2, alpha=0.7, label=f'Valor actual: {error_val:.1f}')
        ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim([0, 1.1])
        ax1.tick_params(axis='both', which='major', labelsize=4)

        # Gráfica 2: Tendencia de la Velocidad
        ax2 = axes[1]
        ax2.set_title('Tendencia de la Velocidad', fontsize=8, fontweight='bold')
        # ax2.set_xlabel('Cambio de Diferencia (km/h/s)', fontsize=6)
        # ax2.set_ylabel('Grado de Membresía', fontsize=6)
        cambio_universe = self.fuzzy_controller.cambio_error.universe
        cambio_val = self.cambio_var.get()
        
        for label, mf in self.fuzzy_controller.cambio_error.terms.items():
            ax2.plot(cambio_universe, mf.mf, label=label.replace('_', ' ').capitalize(), linewidth=2)
        
        ax2.axvline(cambio_val, color='black', linestyle='--', linewidth=2, alpha=0.7, label=f'Valor actual: {cambio_val:.1f}')
        ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim([0, 1.1])
        ax2.tick_params(axis='both', which='major', labelsize=4)

        # Gráfica 3: Acción de Control
        ax3 = axes[2]
        ax3.set_title('Acción de Control', fontsize=8, fontweight='bold')
        # ax3.set_xlabel('Acción (%)', fontsize=6)
        # ax3.set_ylabel('Grado de Membresía', fontsize=6)
        accion_universe = self.fuzzy_controller.accion_control.universe
        
        for label, mf in self.fuzzy_controller.accion_control.terms.items():
            ax3.plot(accion_universe, mf.mf, label=label.replace('_', ' ').capitalize(), linewidth=2)
        
        ax3.axvline(self.last_action, color='red', linestyle='-', linewidth=3, label=f'Salida final: {self.last_action:.1f}')
        ax3.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        ax3.grid(True, alpha=0.3)
        ax3.set_ylim([0, 1.1])
        ax3.tick_params(axis='both', which='major', labelsize=4)

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, self.graph_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
