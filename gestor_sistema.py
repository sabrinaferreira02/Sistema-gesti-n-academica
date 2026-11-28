"""GESTOR DEL SISTEMA : DATOS,CASOS DE USO Y ALGORTIMO DE ORDENAMIENTO"""
from models import(AutenticacionError, Calificacion, CalificacionError, Cursada,
                   Estudiante, Inscripcion, InscripcionError, Materia,Usuario)
from ordenamiento import ordenar_por_quicksort
from datetime import date 

CLAVES_LISTADO = {
    "apellido": lambda e: (e.apellido.lower(), e.nombre.lower()),
    "legajo": lambda e: str(e.legajo)
}

CRITERIOS_HISTORIAL = {
    "fecha": (lambda c: c.fecha_calificacion, False),
    "materia": (lambda c: c.cursada.materia.nombre.lower(), False),
    "nota": (lambda c: c.nota, True),
}

class GestorSistema:
    def __init__(self):
        self.estudiantes = []
        self.cursadas = []
        self.usuarios = {}

    def agregar_usuario(self,usuario):
        self.usuarios[usuario.nombre_usuario] = usuario 

    """CU-16 : Iniciar sesión"""
    def iniciar_sesion(self,nombre_usuario, clave):
        usuario = self.usuarios.get(nombre_usuario)
        if usuario is None:
            raise AutenticacionError("Usuario o contraseña incorrectos")
        if not usuario.verificar_clave(clave):
            raise AutenticacionError("Usuario o contraseña incorrectos")
        return usuario 

    """CU-05 : Consultar correlativas"""
    def consultar_correlativas(self, estudiante, materia):
        """DEVUELVE = (CUMPLE , MATERIAS_FALTANTES)"""
        aprobadas = estudiante.materias_aprobadas()
        faltantes= [m for m in materia.ver_correlativas()if m not in aprobadas]
        return len (faltantes) == 0, faltantes

    """CU-01 : Inscribirse a cursada (incluye CU-05)"""
    def inscribirse_a_cursada(self, estudiante, cursada):
        cumple, faltantes = self.consultar_correlativas(estudiante, cursada.materia)
        if not cumple:
            nombres= ", ".join(m.nombre for m in faltantes)
            raise InscripcionError(f"Correlativas pendientes: {nombres}")
        if cursada.tiene_inscriptos(estudiante):
            raise InscripcionError("El estudiante ya está inscripto en esta cursada")
        if not cursada.hay_cupo():
            raise InscripcionError("No hay cupo disponible en esta cursada")
        inscripcion = Inscripcion(estudiante,cursada)
        inscripcion.confirmar()
        estudiante.inscripciones.append(inscripcion)
        cursada.inscripciones.append(inscripcion)
        return inscripcion

    """CU-08 : Consultar listado de cursada (usa ordenamiento)"""
    def consultar_listado_cursada(self,cursada,orden= "apellido"):
        if orden not in CLAVES_LISTADO:
            raise ValueError(f"Orden no soportado: {orden}")
        return ordenar_por_quicksort(cursada.listar_inscriptos(),
                                   clave= CLAVES_LISTADO[orden])

    """CU-09 Cargar calificaciones"""
    def cargar_calificacion(self,cursada,estudiante,instancia,nota, reemplazar= False, fecha=None):
        if not cursada.tiene_inscriptos(estudiante):
            raise CalificacionError("El estudiante no esta inscripto en la cursada")
        for existente in estudiante.calificaciones:
            if existente.cursada is cursada and existente.instancia == instancia:
                if not reemplazar:
                    raise CalificacionError(
                        f"Ya existe una nota de {instancia} para esta cursada" )
                existente.modificar(nota)
                return existente
        calificacion = Calificacion(estudiante,cursada, nota, instancia,fecha)
        estudiante.calificaciones.append(calificacion)
        return calificacion 

    """CU-03 Consultar historial académico(usa ordenamiento)"""
    def consultar_historial(self,estudiante, orden = "fecha"):
        if orden not in CRITERIOS_HISTORIAL:
            raise ValueError(f"Orden no soportado: {orden}")
        clave, descendente = CRITERIOS_HISTORIAL[orden]
        return ordenar_por_quicksort(estudiante.consultar_historial(),
                                     clave= clave, descendente= descendente)

    """Datos de ejemplo"""
    def cargar_datos_demostracion(self):
        prog1= Materia("Programación I", 1, 96)
        bd= Materia("Base de Datos", 1, 96)
        prog2 = Materia ("Programacion II", 2,96, correlativa= [prog1])
        modelado= Materia("Modelado de Sistemas",2,80, correlativa=[bd])
        self.cursadas = [
            Cursada(prog1, 2025),
            Cursada(bd, 2025),
            Cursada(prog2, 2026, cupo_maximo=3),
            Cursada(modelado, 2026, "virtual"),
        ]
        self.estudiantes =[
            Estudiante("Lucía" ,"Perez","40111222","luciaperez@mail.com", "3511111111", "calle1", "1001"),
            Estudiante("Martin","Gomez","40222333","martingomez@mail.com","3512222222","calle2","1002"),
            Estudiante("Tomas","Tello","40333444","tomastello@mail.com","3513333333","calle3","1003"),
            Estudiante("Zaira","Ferreira","40444555","zairaferreira@mail.com","3514444444","calle4", "1004"),
            Estudiante("Solange", "Ferreira","40555666","solangeferreira@mail.com" ,"3515555555", "calle5","1005"),
        ]
        c_prog1, c_bd = self.cursadas [0], self.cursadas [1]
        notas_prog1 = {"1001": 9, "1002":5, "1003": 7, "1004":8 , "1005":6}
        for est in self.estudiantes:
            self.inscribirse_a_cursada(est, c_prog1)
            self.cargar_calificacion(c_prog1, est, "final", notas_prog1[est.legajo], fecha=date(2025,12,10))
            self.agregar_usuario(Usuario(est.legajo,"1234", "estudiante", est))
        for est in self.estudiantes[:3]:
            self.inscribirse_a_cursada(est, c_bd)
        self.cargar_calificacion(c_bd, self.estudiantes[0], "parcial", 8, fecha=date (2025, 6 , 15))
        self.cargar_calificacion(c_bd, self.estudiantes[2], "parcial",4,fecha=date (2025, 6 , 20))
        self.agregar_usuario(Usuario("docente", "docente123","docente"))