SISTEMA DE GESTIÓN ACADÉMICA (PROGRAMACIÓN II - ITS CÓRDOBA)

App de consola en Python basada en el diagrama de clases y de casos de uso de Modelado de Sistemas.
Flujo elegido: Inscripcion, Calificación e historial académico, con inicio de sesión por rol.

ARCHIVOS=
-MODELS.PY : clases (persona, estudiante, materia, cursada, inscripcion,calificacion,usuario) y excepciones.
-GESTOR_SISTEMA.PY: casos de uso (CU-01, CU-03, CU-05, CU-08, CU-09, CU-16) 
-ordenamiento.py :Algoritmo de ordenamiento por Quicksort, hecho a mano. 
-Main.py : menú de consola con login (datos de prueba cargados).
-Test_sistema.py: tests con unittest (1 por clase y 1 por caso de uso).

CASOS DE USO Y MENÚ : Casos de uso | como se accede |

CU-16 : Iniciar sesión | Al abrir el programa |
CU-01: Inscribirse a cursada | Estudiante, opcion 1 |
CU-05 : Consultar correlativas | Estudiante,opcion 2 |
CU-03 : Consultar historial | Estudiante,opcion 3 / docente, opcion 3 |
CU-08: Listado de cursada | Docente,opcion 1 |
CU-09: Cargar calificaciones | Docente, opcion 2 |



EJECUTAR:
python main.py

Usuarios de prueba: estudiantes 1001 a 1005 (clave1234) y docente (clave docente123).

Tests: python-m unittest -v