"""Tests: 1 por clase implementada y 1 por caso de uso (ejecutar: python -m unittest)"""
import unittest

from gestor_sistema import GestorSistema, ordenar_por_quicksort
from models import (AutenticacionError,Calificacion, CalificacionError, Cursada,
                    Estudiante,Inscripcion, InscripcionError, Materia,Persona, Usuario)

class Basetest(unittest.TestCase):
    def setUp(self):
       self.gestor = GestorSistema()
       self.prog1 = Materia("Programacion I", carga_horaria=96, anio=1)
       self.prog2 = Materia("Programacion II", carga_horaria=96, anio=2, correlativa=[self.prog1])
       self.c1 = Cursada(self.prog1, 2025)
       self.c2 = Cursada(self.prog2, 2026, cupo_maximo=1)
       self.ana = Estudiante("Ana", "Zapata", "1003", "ana@mail.com", "3511111111", "calle1", "1")
       self.bruno = Estudiante("Bruno", "Acosta", "1001", "bruno@mail.com", "3512222222", "calle2", "2")
"""Tests de clases"""
class TestPersona(Basetest):
    def test_es_abstracta_y_modifica_datos(self):
        with self.assertRaises(TypeError):
            Persona("1", "A", "B")
        self.ana.modificar_datos(email= "ana@mail.com")
        self.assertEqual(self.ana.email, "ana@mail.com")
        with self.assertRaises(ValueError):
            self.ana.modificar_datos(dni= "9")

class TestMateria(Basetest):
    def test_correlativas(self):
        self.prog2.agregar_correlativa(self.prog1)
        self.assertEqual(self.prog2.ver_correlativas(), [self.prog1])
        with self.assertRaises(ValueError):
            self.prog2.agregar_correlativa(self.prog2)

class TestCursada(Basetest):
    def test_cupo_e_inscriptos(self):
        self.assertTrue(self.c2.hay_cupo())
        insc = Inscripcion(self.ana, self.c2)
        insc.confirmar()
        self.c2.inscripciones.append(insc)
        self.assertEqual(self.c2.listar_inscriptos(), [self.ana])
        self.assertFalse(self.c2.hay_cupo())

class TestInscripcion(Basetest):
    def test_confirmar_y_cancelar(self):
        insc = Inscripcion(self.ana, self.c1)
        self.assertEqual(insc.estado, "pendiente")
        insc.confirmar()
        self.assertEqual(insc.estado, "confirmada")
        insc.cancelar()
        self.assertEqual(insc.estado,"cancelada")
        with self.assertRaises(InscripcionError):
            insc.confirmar()

class TestCalificacion(Basetest):
    def test_validacion_y_aprobacion(self):
        nota= Calificacion(self.ana, self.c1, 5, "parcial")
        self.assertFalse(nota.aprobada)
        nota.modificar(7)
        self.assertTrue(nota.aprobada)
        with self.assertRaises(CalificacionError):
            Calificacion(self.ana,self.c1, 11, "parcial")
        with self.assertRaises(CalificacionError):
            Calificacion(self.ana, self.c1, 7, "oral")

class TestUsuario(Basetest):
    def test_clave_hasheada_y_bloqueo(self):
        u= Usuario("1003", "secreta","estudiante", self.ana)
        self.assertNotIn("secreta", u._clave_hash)
        self.assertTrue(u.verificar_clave("secreta"))
        for _ in range(Usuario. MAX_INTENTOS):
            self.assertFalse(u.verificar_clave("mala"))
        self.assertTrue(u.bloqueado)
        with self.assertRaises(AutenticacionError):
            u.verificar_clave("secreta")
        with self.assertRaises(ValueError):
            Usuario("x", "y", "estudiante") #Falta el estudiante asociado

"""Test del ordenamiento"""
class TestOrdenamiento(unittest.TestCase):
    def test_ascendente_descendente_y_clave(self):
        original = [5,2,9,1,5]
        self.assertEqual(ordenar_por_quicksort(original),[1,2,5,5,9])
        self.assertEqual(ordenar_por_quicksort(original, descendente=True), [9,5,5,2,1])
        self.assertEqual(original,[5,2,9,1,5])
        self.assertEqual(ordenar_por_quicksort(["bb", "a", "ccc"], clave= len),["a", "bb", "ccc"])
        self.assertEqual(ordenar_por_quicksort([]), [])

"""Test de los casos de uso"""
class Test_CU16_IniciarSesion(Basetest):
    def test_login_correcto_e_incorrecto(self):
        self.gestor.agregar_usuario(Usuario("1003", "1234", "estudiante", self.ana))
        self.assertEqual(self.gestor.iniciar_sesion("1003", "1234").estudiante, self.ana)
        with self.assertRaises(AutenticacionError):
            self.gestor.iniciar_sesion("1003", "mala")
        with self.assertRaises(AutenticacionError):
            self.gestor.iniciar_sesion("no existe", "1234")      

class Test_Cu05_correlativas(Basetest):
    def test_cumple_y_no_cumple(self):
        cumple, faltantes = self.gestor.consultar_correlativas(self.ana, self.prog2)
        self.assertFalse(cumple)
        self.assertEqual(faltantes,[self.prog1])
        self.gestor.inscribirse_a_cursada(self.ana, self.c1)
        self.gestor.cargar_calificacion(self.c1, self.ana, "final", 8)
        self.assertEqual(self.gestor.consultar_correlativas(self.ana, self.prog2),(True, []))

class Test_CU01_inscripcion(Basetest):
    def test_inscripcion_y_reglas(self):
        with self.assertRaises(InscripcionError):
            self.gestor.inscribirse_a_cursada(self.ana,self.c2)
        self.gestor.inscribirse_a_cursada(self.ana, self.c1)
        with self.assertRaises(InscripcionError):
            self.gestor.inscribirse_a_cursada(self.ana, self.c1)
        self.assertEqual(self.c1.listar_inscriptos(), [self.ana])

    def test_sin_cupo(self):
        for est in(self.ana,self.bruno):
            self.gestor.inscribirse_a_cursada(est, self.c1)
            self.gestor.cargar_calificacion(self.c1, est, "final", 9)
        self.gestor.inscribirse_a_cursada(self.ana,self.c2)
        with self.assertRaises(InscripcionError):
            self.gestor.inscribirse_a_cursada(self.bruno, self.c2)

class Test_CU08_LISTADO(Basetest):
    def test_listado_ordenado(self):
        self.gestor.inscribirse_a_cursada(self.ana, self.c1)
        self.gestor.inscribirse_a_cursada(self.bruno, self.c1)
        self.assertEqual(self.gestor.consultar_listado_cursada(self.c1, "apellido"),
                         [self.bruno , self.ana])
        with self.assertRaises(ValueError):
            self.gestor.consultar_listado_cursada(self.c1, "otro")

class Test_CU09_CALIFICACIONES(Basetest):
    def test_carga_y_reemplazo(self):
        with self.assertRaises(CalificacionError):
            self.gestor.cargar_calificacion(self.c1, self.ana, "parcial", 7)
        self.gestor.inscribirse_a_cursada(self.ana, self.c1)
        self.gestor.cargar_calificacion(self.c1, self.ana, "parcial", 7)
        with self.assertRaises(CalificacionError):
            self.gestor.cargar_calificacion(self.c1, self.ana, "parcial", 8,)
        self.gestor.cargar_calificacion(self.c1, self.ana, "parcial", 8, reemplazar=True)
        self.assertEqual([c.nota for c in self.ana.calificaciones], [8])

class Test_CU03_HISTORIAL(Basetest):
    def test_historial_ordenado_por_nota(self):
        self.gestor.inscribirse_a_cursada(self.ana,self.c1)
        for instancia,nota in(("parcial", 5), ("recuperatorio" , 9), ("final",7)):
            self.gestor.cargar_calificacion(self.c1, self.ana, instancia,nota)
        notas= [c.nota for c in self.gestor.consultar_historial(self.ana,"nota")]
        self.assertEqual(notas, [9,7,5])

if __name__ == "__main__":
    unittest.main()