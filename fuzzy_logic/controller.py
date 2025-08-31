import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

class FuzzySpeedController:
    def __init__(self):
        self.setup_fuzzy_variables()
        self.setup_membership_functions()
        self.setup_rules()
        self.setup_control_system()
        self.applied_rules = []

    def setup_fuzzy_variables(self):
        """Variables de entrada y salida"""
        self.error_velocidad = ctrl.Antecedent(np.arange(-50, 51, 1), 'error_velocidad')
        self.cambio_error = ctrl.Antecedent(np.arange(-20, 21, 1), 'cambio_error')
        self.accion_control = ctrl.Consequent(np.arange(-100, 101, 1), 'accion_control')

    def setup_membership_functions(self):
        """Funciones de membresía"""
        # Error de velocidad (Diferencia entre velocidad deseada y actual)
        self.error_velocidad['demasiado_lento'] = fuzz.trimf(self.error_velocidad.universe, [-50, -50, -20])
        self.error_velocidad['lento'] = fuzz.trimf(self.error_velocidad.universe, [-30, -15, 0])
        self.error_velocidad['ideal'] = fuzz.trimf(self.error_velocidad.universe, [-10, 0, 10])
        self.error_velocidad['rapido'] = fuzz.trimf(self.error_velocidad.universe, [0, 15, 30])
        self.error_velocidad['demasiado_rapido'] = fuzz.trimf(self.error_velocidad.universe, [20, 50, 50])

        # Cambio en el error (Tendencia de la diferencia de velocidad)
        self.cambio_error['reduciendo_rapido'] = fuzz.trimf(self.cambio_error.universe, [-20, -20, -8])
        self.cambio_error['reduciendo'] = fuzz.trimf(self.cambio_error.universe, [-12, -6, 0])
        self.cambio_error['sin_cambio'] = fuzz.trimf(self.cambio_error.universe, [-4, 0, 4])
        self.cambio_error['aumentando'] = fuzz.trimf(self.cambio_error.universe, [0, 6, 12])
        self.cambio_error['aumentando_rapido'] = fuzz.trimf(self.cambio_error.universe, [8, 20, 20])

        # Acción de control (Salida)
        self.accion_control['frenar_fuerte'] = fuzz.trimf(self.accion_control.universe, [-100, -100, -40])
        self.accion_control['frenar_suave'] = fuzz.trimf(self.accion_control.universe, [-60, -30, 0])
        self.accion_control['mantener'] = fuzz.trimf(self.accion_control.universe, [-20, 0, 20])
        self.accion_control['acelerar_suave'] = fuzz.trimf(self.accion_control.universe, [0, 30, 60])
        self.accion_control['acelerar_fuerte'] = fuzz.trimf(self.accion_control.universe, [40, 100, 100])

    def setup_rules(self):
        """Reglas difusas con descripciones """
        self.rule_descriptions = [
            "Si la velocidad es DEMASIADO_LENTO y la diferencia se está REDUCIENDO_RAPIDO → ACELERAR_SUAVE.", 
            "Si la velocidad es DEMASIADO_LENTO y la diferencia se está REDUCIENDO → ACELERAR_SUAVE.",
            "Si la velocidad es DEMASIADO_LENTO y la diferencia está SIN_CAMBIO → ACELERAR_FUERTE.",
            "Si la velocidad es DEMASIADO_LENTO y la diferencia se está AUMENTANDO → ACELERAR_FUERTE.",
            "Si la velocidad es DEMASIADO_LENTO y la diferencia se está AUMENTANDO_RAPIDO → FRENAR_SUAVE.",

            "Si la velocidad es LENTO y la diferencia se está REDUCIENDO_RAPIDO → ACELERAR_SUAVE.", 
            "Si la velocidad es LENTO y la diferencia se está REDUCIENDO → MANTENER.",
            "Si la velocidad es LENTO y la diferencia está SIN_CAMBIO → ACELERAR_SUAVE.",
            "Si la velocidad es LENTO y la diferencia se está AUMENTANDO → ACELERAR_FUERTE.",
            "Si la velocidad es LENTO y la diferencia se está AUMENTANDO_RAPIDO → ACELERAR_FUERTE.",
            
            "Si la velocidad es IDEAL y la diferencia se está REDUCIENDO_RAPIDO → FRENAR_SUAVE.",
            "Si la velocidad es IDEAL y la diferencia se está REDUCIENDO → MANTENER.",
            "Si la velocidad es IDEAL y la diferencia está SIN_CAMBIO → MANTENER.",
            "Si la velocidad es IDEAL y la diferencia se está AUMENTANDO → MANTENER.",
            "Si la velocidad es IDEAL y la diferencia se está AUMENTANDO_RAPIDO → ACELERAR_SUAVE.",
            
            "Si la velocidad es RAPIDO y la diferencia se está REDUCIENDO_RAPIDO → FRENAR_FUERTE.",
            "Si la velocidad es RAPIDO y la diferencia se está REDUCIENDO → FRENAR_SUAVE.",
            "Si la velocidad es RAPIDO y la diferencia está SIN_CAMBIO → FRENAR_SUAVE.",
            "Si la velocidad es RAPIDO y la diferencia se está AUMENTANDO → FRENAR_FUERTE.",
            "Si la velocidad es RAPIDO y la diferencia se está AUMENTANDO_RAPIDO → FRENAR_FUERTE.",
            
            "Si la velocidad es DEMASIADO_RAPIDO y la diferencia se está REDUCIENDO_RAPIDO → FRENAR_SUAVE.",
            "Si la velocidad es DEMASIADO_RAPIDO y la diferencia se está REDUCIENDO → FRENAR_SUAVE.",
            "Si la velocidad es DEMASIADO_RAPIDO y la diferencia está SIN_CAMBIO → FRENAR_FUERTE.",
            "Si la velocidad es DEMASIADO_RAPIDO y la diferencia se está AUMENTANDO → FRENAR_FUERTE.", 
            "Si la velocidad es DEMASIADO_RAPIDO y la diferencia se está AUMENTANDO_RAPIDO → FRENAR_FUERTE.",
        ]
    
        self.rules = [
            # DEMASIADO_LENTO
            ctrl.Rule(self.error_velocidad['demasiado_lento'] & self.cambio_error['reduciendo_rapido'], self.accion_control['acelerar_suave']), 
            ctrl.Rule(self.error_velocidad['demasiado_lento'] & self.cambio_error['reduciendo'], self.accion_control['acelerar_suave']),
            ctrl.Rule(self.error_velocidad['demasiado_lento'] & self.cambio_error['sin_cambio'], self.accion_control['acelerar_fuerte']),
            ctrl.Rule(self.error_velocidad['demasiado_lento'] & self.cambio_error['aumentando'], self.accion_control['acelerar_fuerte']),
            ctrl.Rule(self.error_velocidad['demasiado_lento'] & self.cambio_error['aumentando_rapido'], self.accion_control['frenar_suave']),
            
            # LENTO
            ctrl.Rule(self.error_velocidad['lento'] & self.cambio_error['reduciendo_rapido'], self.accion_control['acelerar_suave']), 
            ctrl.Rule(self.error_velocidad['lento'] & self.cambio_error['reduciendo'], self.accion_control['mantener']),
            ctrl.Rule(self.error_velocidad['lento'] & self.cambio_error['sin_cambio'], self.accion_control['acelerar_suave']),
            ctrl.Rule(self.error_velocidad['lento'] & self.cambio_error['aumentando'], self.accion_control['acelerar_fuerte']),
            ctrl.Rule(self.error_velocidad['lento'] & self.cambio_error['aumentando_rapido'], self.accion_control['acelerar_fuerte']),
            
            # IDEAL
            ctrl.Rule(self.error_velocidad['ideal'] & self.cambio_error['reduciendo_rapido'], self.accion_control['frenar_suave']),
            ctrl.Rule(self.error_velocidad['ideal'] & self.cambio_error['reduciendo'], self.accion_control['mantener']),
            ctrl.Rule(self.error_velocidad['ideal'] & self.cambio_error['sin_cambio'], self.accion_control['mantener']),
            ctrl.Rule(self.error_velocidad['ideal'] & self.cambio_error['aumentando'], self.accion_control['mantener']),
            ctrl.Rule(self.error_velocidad['ideal'] & self.cambio_error['aumentando_rapido'], self.accion_control['acelerar_suave']),
            
            # RAPIDO
            ctrl.Rule(self.error_velocidad['rapido'] & self.cambio_error['reduciendo_rapido'], self.accion_control['frenar_fuerte']),
            ctrl.Rule(self.error_velocidad['rapido'] & self.cambio_error['reduciendo'], self.accion_control['frenar_suave']),
            ctrl.Rule(self.error_velocidad['rapido'] & self.cambio_error['sin_cambio'], self.accion_control['frenar_suave']),
            ctrl.Rule(self.error_velocidad['rapido'] & self.cambio_error['aumentando'], self.accion_control['frenar_fuerte']),
            ctrl.Rule(self.error_velocidad['rapido'] & self.cambio_error['aumentando_rapido'], self.accion_control['frenar_fuerte']),
            
            # DEMASIADO_RAPIDO
            ctrl.Rule(self.error_velocidad['demasiado_rapido'] & self.cambio_error['reduciendo_rapido'], self.accion_control['frenar_suave']),
            ctrl.Rule(self.error_velocidad['demasiado_rapido'] & self.cambio_error['reduciendo'], self.accion_control['frenar_suave']),
            ctrl.Rule(self.error_velocidad['demasiado_rapido'] & self.cambio_error['sin_cambio'], self.accion_control['frenar_fuerte']),
            ctrl.Rule(self.error_velocidad['demasiado_rapido'] & self.cambio_error['aumentando'], self.accion_control['frenar_fuerte']), 
            ctrl.Rule(self.error_velocidad['demasiado_rapido'] & self.cambio_error['aumentando_rapido'], self.accion_control['frenar_fuerte']),
        ]
        
    def setup_control_system(self):
        """Configurar el sistema de control."""
        self.control_system = ctrl.ControlSystem(self.rules)
        self.simulation = ctrl.ControlSystemSimulation(self.control_system)
        
    def get_membership_degrees(self, error_vel, cambio_err):
        """Obtener los grados de membresía para valores dados."""
        error_memberships = {label: fuzz.interp_membership(self.error_velocidad.universe, mf.mf, error_vel) for label, mf in self.error_velocidad.terms.items()}
        cambio_memberships = {label: fuzz.interp_membership(self.cambio_error.universe, mf.mf, cambio_err) for label, mf in self.cambio_error.terms.items()}
        return error_memberships, cambio_memberships
        
    def calculate_control_action(self, error_vel, cambio_err):
        """Calcular la acción de control y las reglas aplicadas."""
        try:
            self.simulation.input['error_velocidad'] = error_vel
            self.simulation.input['cambio_error'] = cambio_err
            self.simulation.compute()
            
            error_memberships, cambio_memberships = self.get_membership_degrees(error_vel, cambio_err)
            
            self.applied_rules = []
            
            # Mapeo de términos originales 
            term_mapping = {
                'negativo_grande': 'demasiado_lento', 'negativo': 'lento', 'cero': 'ideal',
                'positivo': 'rapido', 'positivo_grande': 'demasiado_rapido',
                'decreciendo_rapido': 'reduciendo_rapido', 'decreciendo': 'reduciendo',
                'estable': 'sin_cambio', 'aumentando': 'aumentando', 'aumentando_rapido': 'aumentando_rapido'
            }
            
            # Recrear la lógica de las reglas para la visualización
            rule_combinations = [
                ('negativo_grande', 'decreciendo_rapido', 'frenar_fuerte'), ('negativo_grande', 'decreciendo', 'frenar_fuerte'), ('negativo_grande', 'estable', 'frenar_suave'), ('negativo_grande', 'aumentando', 'frenar_suave'), ('negativo_grande', 'aumentando_rapido', 'mantener'),
                ('negativo', 'decreciendo_rapido', 'frenar_fuerte'), ('negativo', 'decreciendo', 'frenar_suave'), ('negativo', 'estable', 'frenar_suave'), ('negativo', 'aumentando', 'mantener'), ('negativo', 'aumentando_rapido', 'acelerar_suave'),
                ('cero', 'decreciendo_rapido', 'frenar_suave'), ('cero', 'decreciendo', 'mantener'), ('cero', 'estable', 'mantener'), ('cero', 'aumentando', 'mantener'), ('cero', 'aumentando_rapido', 'acelerar_suave'),
                ('positivo', 'decreciendo_rapido', 'acelerar_suave'), ('positivo', 'decreciendo', 'mantener'), ('positivo', 'estable', 'acelerar_suave'), ('positivo', 'aumentando', 'acelerar_suave'), ('positivo', 'aumentando_rapido', 'acelerar_fuerte'),
                ('positivo_grande', 'decreciendo_rapido', 'mantener'), ('positivo_grande', 'decreciendo', 'acelerar_suave'), ('positivo_grande', 'estable', 'acelerar_suave'), ('positivo_grande', 'aumentando', 'acelerar_fuerte'), ('positivo_grande', 'aumentando_rapido', 'acelerar_fuerte')
            ]
            
            for i, (error_term, cambio_term, output_term) in enumerate(rule_combinations):
                activation_degree = min(error_memberships[term_mapping[error_term]], cambio_memberships[term_mapping[cambio_term]])
                if activation_degree > 0.001:
                    self.applied_rules.append({
                        'rule_number': i + 1,
                        'description': self.rule_descriptions[i],
                        'activation': activation_degree,
                        'error_membership': error_memberships[term_mapping[error_term]],
                        'cambio_membership': cambio_memberships[term_mapping[cambio_term]],
                        'output_term': output_term
                    })
            
            self.applied_rules.sort(key=lambda x: x['activation'], reverse=True)
            
            return self.simulation.output['accion_control']
            
        except Exception as e:
            self.applied_rules = []
            return 0.0
