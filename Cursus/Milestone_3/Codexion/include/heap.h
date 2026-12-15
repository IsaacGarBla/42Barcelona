/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   heap.h                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 20:18:21 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/15 20:19:02 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <stdlib.h>

typedef struct heap
{
	void	**data;
	int		size;
	int		capacity;
	int		(*heap_compare)(const void *, const void *);
}	t_heap;

t_heap	*heap_create(int capacity,
			int (*heap_compare)(const void *, const void *));
int		heap_push(t_heap *heap, void *element);
void	*heap_pop(t_heap *heap);
void	*heap_peek(t_heap *heap);
void	heap_destroy(t_heap *heap, void (*destroy)(void *));
