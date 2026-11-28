"""" Menú de consola con inicio de sesion  por rol """
from gestor_sistema import GestorSistema
from models import ErrorDeNegocio 

MENU_ESTUDIANTE = """
==== Menú Estudiante ====
1. Inscribirme a una cursada                (CU-01)
2. Consultar historial de una materia       (CU-05)
3. Ver mi historial académico (ordenado)    (CU-03)
0. Cerrar sesion
"""

MENU_DOCENTE = """
==== Menú Docente ====
1. Ver listado de cursada (ordenado)          (CU-08)
2. Cargar una calificación a un estudiante    (CU-09)
3. Ver historial de un estudiante             (CU-03)
0. Cerrar sesion
"""

def elegir(titulo, opciones):
    print(f"\n{titulo}")
    for i, opcion in enumerate(opciones, 1):
        print(f"{i}. {opcion}")
    while True: 
        texto= input("Ingrese un número (0 para cancelar): ").strip()
        if texto == "0":
            return None
        if texto.isdigit() and 1 <= int(texto) <= len(opciones):
            return opciones[int(texto) - 1]
        print ("Opción inválida. Intente nuevamente.")

def pedir_nota():
    while True:
        texto = input("Nota (1 a 10): ").strip().replace(",", ".")
        try:
            return float(texto)
        except ValueError:
            print("Ingresa un número.")

def mostrar_historial(gestor,estudiante):
    orden = elegir("Ordenar por :", ["fecha", "materia", "nota"])
    if not orden:
        return
    historial = gestor.consultar_historial(estudiante, orden)
    print(f"\nHistorial de {estudiante.nombre_completo()} (ordenado por {orden}):")
    if not historial:
        print("No hay calificaciones registradas.")
    for c in historial:
        estado = "Aprobado" if c.nota >=4 else "Desaprobado"
        print(f"{c.fecha_calificacion} - {c.cursada.materia.nombre} - {c.instancia} : {c.nota} - ({estado})")

"""Acciones de estudiante"""
def accion_inscribirse(gestor,usuario):
    cursada = elegir ( "Cursada:", gestor.cursadas)
    if cursada:
        gestor.inscribirse_a_cursada(usuario.estudiante, cursada)
        print(f"Inscripción confirmada en {cursada}")

def accion_correlativas(gestor,usuario):
    cursada = elegir("materia:", gestor.cursadas)
    if cursada:
        cumple,faltantes = gestor.consultar_correlativas(usuario.estudiante, cursada.materia)
        if cumple:
            print(f"El estudiante cumple con todas las correlativas.")
        else:
            print("No cumplis. Te falta aprobar : " + ", ".join([m.nombre for m in faltantes]))

def accion_mi_historial(gestor,usuario):
    mostrar_historial(gestor,usuario.estudiante)


"""Acciones de docente"""

def accion_listado(gestor,usuario):
    cursada = elegir ("Cursada:" , gestor.cursadas)
    orden = cursada and elegir ("Orden por:", ["apellido", "legajo"])
    if not orden:
        return
    print(f"/n Inscriptos en {cursada} (por {orden})")
    inscriptos = gestor.consultar_listado_cursada(cursada, orden)
    if not inscriptos:
        print("(sin inscriptos)")
    for est in inscriptos:
        print(f"{est}")


def accion_cargar_nota(gestor,usuario):
    cursada= elegir("Cursada:", gestor.cursadas)
    estudiante=cursada and elegir ("Estudiante inscripto: ", cursada.listar_inscriptos())
    instancia=estudiante and elegir ("Instancia:", ["recuperatorio","parcial", "final"])
    if not instancia:
        return
    nota = pedir_nota()
    try:
        gestor.cargar_calificacion(cursada,estudiante,instancia,nota)
    except ErrorDeNegocio as error:
        if "Ya existe" not in str(error):
            raise
        if input (f"{error}. ¿Reemplazar? (s/n):").strip().lower()!= "s":
            return
        gestor.cargar_calificacion(cursada,estudiante,nota,reemplazar= True)
    print("Calificación registrada")

def accion_historial_estudiante(gestor,usuario):
    estudiante = elegir("Estudiante:", gestor.estudiantes)
    if estudiante:
        mostrar_historial(gestor,estudiante)

MENUS = {
    "estudiante":(MENU_ESTUDIANTE, {"1": accion_inscribirse, "2":accion_correlativas,
                                     "3": accion_mi_historial}),
    "docente": (MENU_DOCENTE, {"1":accion_listado , "2": accion_cargar_nota,
                               "3": accion_historial_estudiante}),
}

def pantalla_login(gestor):
    print("\n==== Sistema de gestón académica====")
    print("(Demo) estudiantes: usuario 1001 a 1005, clave 1234 | docente: (usuario :docente ), (clave:docente123)")
    while True:
        nombre= input("Usuario (0 para salir):").strip()
        if nombre == "0":
            return None
        clave = input ("Contraseña:")
        try:
            usuario= gestor.iniciar_sesion(nombre,clave)
            print(f"Sesion iniciada como {usuario.rol}.")
            return usuario
        except ErrorDeNegocio as error:
            print(f"Error: {error}")

def sesion(gestor,usuario):
    texto_menu, acciones = MENUS[usuario.rol]
    while True:
        print(texto_menu)
        eleccion = input("Opción:").strip()
        if eleccion == "0":
            print("Sesion cerrada")
            return
        accion= acciones.get(eleccion)
        if not accion:
            print("Opcion invalida.")
            continue
        try:
            accion(gestor,usuario)
        except ErrorDeNegocio as error:
            print(f"No se pudo completar la operacion: {error}")

def main():
    gestor= GestorSistema()
    gestor.cargar_datos_demostracion()
    while True:
        usuario = pantalla_login(gestor)
        if usuario is None:
            print("¡Hasta luego!")
            return
        sesion(gestor,usuario)

if __name__ == "__main__":
    main()