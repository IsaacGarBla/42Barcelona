#include "heap.h"
#include <stdio.h>

/*
    It compares two elements.
          if (left < heap->size && 
            heap->heap_compare(heap->data[left], heap->data[position]) <= 0) {
            lowest = left;
        }

    Parameters:
        elem1, elem2 - elements to compare.
    
    Returns:
        0 if elements are equal.
        > 0 if eleme1 is greater than elem2
        < 0 if elem1 is lower than elem2 
*/
int compare(const void *elem1, const void *elem2) {
    return *(const int*)elem1 - *(const int*)elem2;
}

int main() {
    int i;
    int vector[5] = {200, 15, 40, 3, 12};
    Heap *heap;

    heap = heap_create(5, &compare);
    if (heap == NULL) {
        printf("No se pudo crear el 'heap'");
        return 0;
    }

    printf("Creando el 'heap'....\n");
    for (i = 0; i < 5; i++){
        if (heap_push(heap, &vector[i]))
            printf("Error añadiendo elemento al 'heap'.\n");
    } 
    printf("Mostrando 'heap'...\n");
    for (i = 0; i < heap->size ; i++){
        printf("Elemento en la posición %d es %d.\n", i, *(int *)heap->data[i]);
    } 
    printf("Recuperando el 'heap'...\n");
    while (heap->size > 0)
        printf("El elemento en la posición TOP es: %d\n",*(int *)heap_pop(heap));
    printf("Destruyendo el 'heap'...\n");    
    heap_destroy(heap, NULL);

    return 1;
}
