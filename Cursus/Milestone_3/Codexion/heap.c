#include "heap.h"

void    heap_down(Heap *heap, int position);
static void heap_swap(void **a, void **b);

static void heap_swap(void **a, void **b) {
    void *tmp;

    tmp = *a;
    *a = *b;
    *b = tmp;
}

/*
    Creates a new heap with the specified capacity and comparison function.
    
    Parameters:
        capacity:       the maximum number of elements the heap can hold
        heap_compare:   a pointer to a comparison function that defines 
                        the ordering of elements in the heap. This function 
                        should return a negative value if the first argument
                        is less than the second, zero if they are equal, 
                        and a positive value if the first argument is greater
                        than the second.
    
    Returns:
        A pointer to the newly created heap, or NULL if memory allocation fails.
*/
Heap *heap_create(int capacity,
                  int (*heap_compare)(const void *, const void *)) {

    Heap    *heap;

    heap = malloc(sizeof(Heap));
    if (!heap) {
        return NULL;
    }

    heap->data = malloc(sizeof(void *) * capacity);
    if (!heap->data) {
        free(heap);
        return NULL;
    }

    heap->size = 0;
    heap->capacity = capacity;
    heap->heap_compare = heap_compare;

    return heap;
}

/*
    Adds an element to the heap.
    
    Parameters:
        heap - pointer to the heap structure
        element - pointer to the element to be added
    
    Returns:
        0 on success, -1 on failure (e.g., if the heap is NULL.
*/
int heap_push(Heap *heap, void *element) {
    int position;
    int parent;

    // Check if the heap exists.
    if (!heap)
        return -1;

    // check if there is enough space to add the element.
    if (heap->size == heap->capacity)
        return -1;
    
    position = heap->size;
    heap->data[position] = element;
    heap->size++;

    while (position > 0) {
        parent = (position - 1) / 2;
        if (heap->heap_compare(heap->data[position],
                                 heap->data[parent]) >= 0)
            break;
        heap_swap(&heap->data[position], &heap->data[parent]);
        position = parent;
    }
    return 0;
}

/*  Retunrs the element a the top of the heap deleting it 
    from the heap.
    
    Parameters:
        heap: the heap to inspect.

    Return:
        NULL if the heap doesn't exist or is empty.
        Otherwise, the element at the top of the heap.

*/
void    *heap_pop(Heap *heap) {

    void    *result;

    // Check if the heap exists.
    if (!heap)
        return NULL;

    // Check if there are any element in the heap.
    if (heap->size == 0)
        return NULL;

    result = heap->data[0];
    heap->size--;
    if (heap->size > 0) {
        heap->data[0] = heap->data[heap->size];
        heap_down(heap, 0);
    }
    return result;
}

/*
    Moves an element down the heap to maintain the heap property.
    
    Parameters:
        heap - pointer to the heap structure
        position - index of the element to move down
    
    Returns:
        None
*/
void    heap_down(Heap *heap, int position) {
    int left, right, lowest;

    left = position * 2 + 1;
    right = position * 2 + 1;

    while (1) {
        lowest = position;
        if (left < heap->size && 
            heap->heap_compare(heap->data[left], heap->data[position]) <= 0) {
            lowest = left;
        }
        if (right < heap->size && 
            heap->heap_compare(heap->data[right], heap->data[position]) <= 0) {
            lowest = right;
        }
        if (lowest == position)
            break;
        heap_swap(&heap->data[position], &heap->data[lowest]);
        position = lowest;
    }
}

/*  Retunrs the element a the top of the heap without delete it 
    from the heap.
    
    Parameters:
        heap: the heap to inspect.

    Return:
        NULL if the heap doesn't exist or is empty.
        Otherwise, the element at the top of the heap.

*/
void    *heap_peek(Heap *heap) {
    // Check if the heap exists.
    if (!heap)
        return NULL;

    // Check if there are any element in the heap.
    if (heap->size == 0)
        return NULL;

    return heap->data[0];
}

void    heap_destroy(Heap *heap, void (*destroy)(void *)) {
    int i;

    // check if the heap is empty
    if (heap == NULL)
        return;    
    
    // Check if there is a function to destroy de elements.
    if (destroy != NULL) {
        for (i = 0; i < heap->size; i++)
            destroy(heap->data[i]);
    }
    free(heap->data);
    free(heap);
}
