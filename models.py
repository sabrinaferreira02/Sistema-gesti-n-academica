#Clases del sistema academico basadas en el diagrama de clases de modelado.
import hashlib
from abc import ABC, abstractmethod
from datetime import date 

NOTA_MINIMA = 1
NOTA_MAXIMA = 10
NOTA_REGULAR = 4
NOTA_PROMOCION = 7
INSTANCIAS = ("parcial", "recuperatorio", "final" )


"""Excepciones"""
class ErrorDeNegocio(Exception):
    """base de los errores por reglas de negocio incumplidos"""

class InscripcionError(ErrorDeNegocio):
    """no se pudo registrar una inscripción"""

class CalificacionError(ErrorDeNegocio):
    """no se pudo registrar una calificación"""

class AutenticacionError (ErrorDeNegocio):
    """Fallo el inicio de sesión"""

#Personas

class Persona(ABC):
       """abstracta que representa a una persona en el sistema académico. (estudiante,docente,administrativo)"""

       CAMPO_MODIFICABLES = ("nombre", "apellido", "dni", "email", "telefono", "domicilio")

       def __init__(self, nombre, apellido, dni, email, telefono, domicilio):
            self.nombre = nombre
            self.apellido = apellido
            self.dni = dni
            self.email = email
            self.telefono = telefono
            self.domicilio = domicilio

       @abstractmethod
        
       def rol(self):
            """rol de la persona en el sistema académico (estudiante, docente, administrativo)"""
    
       def nombre_completo(self):
            return f"{self.nombre}, {self.apellido}"

       @staticmethod
       def validar_dni(dni): 
        dni_str = str(dni)
        if not dni_str.isdigit() or len(dni_str) < 3:
         raise ValueError("DNI inválido: debe ser un número de al menos 3 dígitos")

       def modificar_datos(self, **datos):
            for campo, valor in datos.items():
                if campo not in self.CAMPO_MODIFICABLES:
                    raise ValueError(f"Campo {campo} no es modificable")
                if campo == "dni":
                    valor = self.validar_dni(valor)
                    setattr(self, campo, valor)

class Estudiante(Persona):
    def __init__(self, nombre, apellido, dni, email, telefono, domicilio, legajo, fecha_ingreso=None,
                 contacto_emergencia="", **datos_persona):
        super().__init__(nombre, apellido, dni,email,telefono,domicilio, **datos_persona)
        self.legajo = legajo
        self.fecha_ingreso = fecha_ingreso or date.today()
        self.contacto_emergencia = contacto_emergencia
        self.inscripciones = []  # Lista de inscripciones del estudiante
        self.calificaciones = []  # Lista de calificaciones del estudiante 

    def rol(self):
        return "estudiante"

    def consultar_historial(self):
        """Devuelve el historial académico del estudiante"""
        return list(self.calificaciones)

    def materias_aprobadas(self):
        """Devuelve una lista de materias aprobadas por el estudiante"""
        return [calificacion.cursada.materia for calificacion in self.calificaciones if calificacion.nota >= NOTA_PROMOCION]

    def __str__(self):
        return f"{self.legajo} - {self.nombre_completo()}"


"""Academico"""    

class Materia:
    """Representa una materia en el sistema académico"""

    def __init__(self, nombre, carga_horaria,anio, correlativa=None):
        self.nombre = nombre
        self.anio = anio 
        self.carga_horaria = carga_horaria
        self.correlativa = list (correlativa or [] ) # Lista de materias correlativas

    def ver_correlativas(self):
        """Devuelve una lista de materias correlativas"""
        return list(self.correlativa)

    def agregar_correlativa(self, materia):
        if materia is self:
            raise ValueError("Una materia no puede ser correlativa de sí misma")
        if materia not in self.correlativa:
            self.correlativa.append(materia)

    def __str__(self):
        return f"{self.nombre} ({self.anio} anio)" 

class Cursada : 
    """Dictado completo de una materia en un año académico, con docentes y estudiantes inscriptos"""
    def __init__(self, materia, ciclo_lectivo, modalidad= "presencial", cupo_maximo=60):
        self.materia = materia
        self.ciclo_lectivo = ciclo_lectivo
        self.modalidad = modalidad
        self.cupo_maximo = cupo_maximo
        self.inscripciones = []

    def listar_inscriptos(self):
        """Devuelve una lista de estudiantes inscriptos en la cursada"""
        return [inscripcion.estudiante for inscripcion in self.inscripciones if inscripcion.estado == "confirmada"]

    def tiene_inscriptos(self,estudiante):
        return estudiante in self.listar_inscriptos()

    def hay_cupo(self):
        """Devuelve True si hay cupo disponible en la cursada, False en caso contrario"""
        return len(self.listar_inscriptos()) < self.cupo_maximo

    def __str__(self):
        return f"{self.materia.nombre} - {self.ciclo_lectivo} ({self.modalidad})"

class Inscripcion: 
    def __init__ (self, estudiante, cursada, fecha_inscripcion=None):
        self.estudiante = estudiante
        self.cursada = cursada
        self.fecha_inscripcion = fecha_inscripcion or date.today()
        self.estado = "pendiente"  # Estado de la inscripción: pendiente, confirmada, cancelada

    def confirmar(self):
        """Confirma la inscripción del estudiante en la cursada"""
        if self.estado == "cancelada":
            raise InscripcionError("no se puede confirmar una inscripción cancelada")
        self.estado = "confirmada"

    def cancelar(self):
        """Cancela la inscripción del estudiante en la cursada"""
        self.estado = "cancelada" 

class Calificacion:
    def __init__(self, estudiante, cursada, nota, instancia, fecha_calificacion=None):
        if instancia not in INSTANCIAS:
            raise CalificacionError(f"instancia invalida :{INSTANCIAS}")
        self.estudiante = estudiante
        self.cursada = cursada
        self.nota = self._validar_nota(nota)
        self.instancia = instancia
        self.fecha_calificacion = fecha_calificacion or date.today()

    @staticmethod
    def _validar_nota(nota):
        if not isinstance(nota, (int, float)):
            raise CalificacionError("La nota debe ser un número")
        if not NOTA_MINIMA <= nota <= NOTA_MAXIMA:
            raise CalificacionError(f"La nota debe estar entre {NOTA_MINIMA} y {NOTA_MAXIMA}")

        return nota 

    def modificar(self,nueva_nota):
        self.nota = self._validar_nota(nueva_nota)

    @property
    def aprobada(self):
        return self.nota >= 6
    @property
    def esta_regular(self):
        return self.nota >= NOTA_REGULAR

    @property
    def promocionada(self):
        return self.nota >= NOTA_PROMOCION


    @property
    def estado(self):
        if self.promocionada:
            return "promocionada"
        if self.esta_regular:
            return "regular"
        
        return "libre"

"""autenticacion""" 

class Usuario: 
    """Cuenta de acesso al sistema : la clave se guarda como hash nunca en texto plano""" 
    ROLES = ("estudiante", "docente", "coordinador")
    MAX_INTENTOS = 3

    def __init__(self, nombre_usuario, clave, rol, estudiante =None): 
        if rol not in self.ROLES:
            raise ValueError(f"Rol inválido: {rol}")
        if rol == "estudiante" and estudiante is None:
            raise ValueError("Se debe asociar un estudiante a un usuario con rol 'estudiante'")
        self.nombre_usuario = nombre_usuario 
        self.rol= rol 
        self.estudiante = estudiante
        self.intentos_fallidos = 0
        self._clave_hash = self._hashear(clave)

    @staticmethod
    def _hashear(clave):
        """Devuelve el hash de la clave"""
        return hashlib.sha256(clave.encode('utf-8')).hexdigest()

    @property
    def bloqueado(self):
        """Devuelve True si el usuario está bloqueado por intentos fallidos"""
        return self.intentos_fallidos >= self.MAX_INTENTOS

    def verificar_clave(self, clave):
        """Verifica si la clave ingresada es correcta"""
        if self.bloqueado:
            raise AutenticacionError(
                "Usuario bloqueado por intentos fallidos, comuniquese con la cordinación")
        if self._hashear(clave) == self._clave_hash:
            self.intentos_fallidos = 0  # Reinicia los intentos fallidos al ingresar correctamente
            return True
        self.intentos_fallidos += 1
        return False
            

