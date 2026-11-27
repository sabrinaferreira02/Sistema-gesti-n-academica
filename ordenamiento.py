"""Algoritmo de ordenamiento (quicksort)"""

def ordenar_por_quicksort(elementos, clave=lambda x: x, descendente= False):
    """Devuelve una lista nueva ordenada, sin modificar la original"""
    lista = list(elementos)
    if len(lista) <= 1:
        return lista
    pivote = clave(lista[len(lista) // 2])
    menores = [e for e in lista if clave(e) < pivote]
    iguales= [e for e in lista if clave (e)== pivote]
    mayores= [e for e in lista if clave(e) > pivote]
    if descendente:
        return(ordenar_por_quicksort(mayores, clave, True)
               + iguales
               + ordenar_por_quicksort(menores,clave, True))
    return(ordenar_por_quicksort(menores,clave)
           + iguales
           + ordenar_por_quicksort(mayores, clave))
