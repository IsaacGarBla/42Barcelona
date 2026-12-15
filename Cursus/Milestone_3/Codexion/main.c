/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:49:39 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/15 20:51:15 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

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
int	compare(const void *elem1, const void *elem2)
{
	return (*(const int *)elem1 - *(const int *)elem2);
}

int	main(void)
{
	int		i;
	int		vector[5] = {200, 15, 40, 3, 12};
	t_heap	*heap;

	heap = heap_create(5, &compare);
	if (heap == NULL)
	{
		printf("No se pudo crear el 'heap'");
		return (0);
	}
	printf("Creando el 'heap'....\n");
	i = 0;
	while (i < 5)
	{
		if (heap_push(heap, &vector[i]))
			printf("Error añadiendo elemento al 'heap'.\n");
		i++;
	}
	printf("Mostrando 'heap'...\n");
	i = 0;
	while (i < heap->size)
	{
		printf("Elemento en la posición %d es %d.\n", i, *(int *)heap->data[i]);
		i++;
	}
	printf("Recuperando el 'heap'...\n");
	while (heap->size > 0)
		printf("El elemento en la posición TOP es: %d\n",
			*(int *) heap_pop(heap));
	printf("Destruyendo el 'heap'...\n");
	heap_destroy(heap, NULL);
	return (1);
}
