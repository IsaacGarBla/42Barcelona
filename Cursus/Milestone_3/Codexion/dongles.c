/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongles.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42barcelona.    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:50:19 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 01:51:35 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "dongles.h"

static int heap_compare(const void *elem1, const void *elem2) 
{
	const t_dongle_heap_element	*a;
	const t_dongle_heap_element *b;

	a = (const t_dongle_heap_element*) elem1;
	b = (const t_dongle_heap_element*) elem2;
	
	return (a->time_stamp - b->time_stamp);
}

/*
	Inits the dongle context.

	Parameters:
		dongle_context: the dongle context to create de heap.
		id_dongled:		the id to assign to this dongle.
		dongle_coldown:	the dongle coldown time (in ms)
		heap_compare:	function to compare heap elementes.
		size_heaps:		max elements of the heap.

	Return:
		1 - if the context can be initialized.
		0 - Otherwise.	
*/
static int	init_dongle_context(t_dongle_context *dongle_context,
	int id_dongle,
	int (*heap_compare)(const void *, const void *),
	int	heap_size)
{
	dongle_context->id = id_dongle;
	dongle_context->owner = -1;
	dongle_context->state = FREE;
	pthread_mutex_init(&dongle_context->mutex, NULL);
	pthread_cond_init(&dongle_context->cond, NULL);
	dongle_context->waiting_heap
			= heap_create(heap_size, heap_compare);
	if (dongle_context->waiting_heap == NULL)
			return (0);
	return (1);
}

int create_dongles(t_compiler *compiler)
{
	t_dongle_context	*tmp;
	int					i;

	tmp = malloc(sizeof(t_dongle_context) * compiler->n_workers);
	if (tmp == NULL)
		return (0);
	i = 0;
	compiler->dongles_context = tmp;
	while (i < compiler->n_workers)
		tmp[i++].waiting_heap = NULL;
	while (i < compiler->n_workers)
	{
		if (!init_dongle_context(&tmp[i],
			i, &heap_compare, compiler->n_workers))
			{
				destroy_dongles(compiler);
				return (0);
			}
		i++;
	}
	return (1);
}

void	destroy_dongles(t_compiler *compiler)
{
	int	i;

	i = 0;
	while (i < compiler->n_workers)
	{
		heap_destroy(compiler->dongles_context[i].waiting_heap, NULL);
		i++;
	}
	free(compiler->dongles_context);
}
