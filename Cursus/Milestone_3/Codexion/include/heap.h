#include <stdlib.h>

typedef struct {
    void **data;
    int size;
    int capacity;
    int (*heap_compare)(const void *, const void *);
} Heap;

Heap *heap_create(int capacity,
                  int (*heap_compare)(const void *, const void *));
int heap_push(Heap *heap, void *element);
void    *heap_pop(Heap *heap);
void    *heap_peek(Heap *heap);
void    heap_destroy(Heap *heap, void (*destroy)(void *));
