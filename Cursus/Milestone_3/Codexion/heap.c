/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   heap.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:49:29 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 13:25:45 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "heap.h"

static void	heap_swap(void **a, void **b)
{
	void	*tmp;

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
t_heap	*heap_create(int capacity,
					int (*heap_compare)(const void *, const void *))
{
	t_heap	*heap;

	heap = malloc(sizeof(t_heap));
	if (heap == NULL)
	{
		return (NULL);
	}
	heap->data = malloc(sizeof(void *) * capacity);
	if (!heap->data)
	{
		free(heap);
		return (NULL);
	}
	heap->size = 0;
	heap->capacity = capacity;
	heap->heap_compare = heap_compare;
	return (heap);
}

/*
    Adds an element to the heap.
    
    Parameters:
        heap - pointer to the heap structure
        element - pointer to the element to be added
    
    Returns:
        0 on success, -1 on failure (e.g., if the heap is NULL).
*/
int	heap_push(t_heap *heap, void *element)
{
	int	position;
	int	parent;

	if (heap == NULL)
		return (-1);
	if (heap->size == heap->capacity)
		return (-1);
	position = heap->size;
	heap->data[position] = element;
	heap->size++;
	while (position > 0)
	{
		parent = (position - 1) / 2;
		if (heap->heap_compare(heap->data[position],
				heap->data[parent]) >= 0)
			break ;
		heap_swap(&heap->data[position], &heap->data[parent]);
		position = parent;
	}
	return (0);
}

/*  Retunrs the element a the top of the heap deleting it 
    from the heap.
    
    Parameters:
        heap: the heap to inspect.

    Return:
        NULL if the heap doesn't exist or is empty.
        Otherwise, the element at the top of the heap.

*/
void	*heap_pop(t_heap *heap)
{
	void	*result;

	if (heap == NULL)
		return (NULL);
	if (heap->size == 0)
		return (NULL);
	result = heap->data[0];
	heap->size--;
	if (heap->size > 0)
	{
		heap->data[0] = heap->data[heap->size];
		heap_down(heap, 0);
	}
	return (result);
}

/*
    Moves an element down the heap to maintain the heap property.
    
    Parameters:
        heap - pointer to the heap structure
        position - index of the element to move down
    
    Returns:
        None
*/
void	heap_down(t_heap *heap, int position)
{
	int	left;
	int	right;
	int	lowest;

	left = position * 2 + 1;
	right = position * 2 + 1;
	while (1)
	{
		lowest = position;
		if (left < heap->size
			&& heap->heap_compare(heap->data[left], heap->data[position]) <= 0)
			lowest = left;
		if (right < heap->size
			&& heap->heap_compare(heap->data[right], heap->data[position]) <= 0)
			lowest = right;
		if (lowest == position)
			break ;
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
void	*heap_peek(t_heap *heap)
{
	if (heap == NULL)
		return (NULL);
	if (heap->size == 0)
		return (NULL);
	return (heap->data[0]);
}

void	heap_destroy(t_heap *heap, void (*destroy)(void *))
{
	int	i;

	if (heap == NULL)
		return ;
	if (destroy != NULL)
	{
		i = 0;
		while (i < heap->size)
		{
			destroy(heap->data[i]);
			i++;
		}
	}
	free(heap->data);
	free(heap);
}
