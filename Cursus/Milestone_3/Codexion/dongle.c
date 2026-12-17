/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle.c                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:50:19 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 17:58:12 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "dongle.h"

static int	heap_compare(const void *elem1, const void *elem2)
{
	const t_d_heap_element	*a;
	const t_d_heap_element	*b;

	a = (const t_d_heap_element *) elem1;
	b = (const t_d_heap_element *) elem2;
	return (a->time_stamp - b->time_stamp);
}

/*
	Inits the dongle context.

	Parameters:
		d_context: the dongle context to create de heap.
		id_dongled:		the id to assign to this dongle.
		dongle_coldown:	the dongle coldown time (in ms)
		heap_compare:	function to compare heap elementes.
		size_heaps:		max elements of the heap.

	Return:
		1 - if the context can be initialized.
		0 - Otherwise.	
*/
static int	init_d_context(t_compiler *c, int id_dongle,
	int (*heap_compare)(const void *, const void *),)
{
	c->d_context[id_dongle - 1].id = id_dongle;
	c->d_context[id_dongle - 1].owner = -1;
	c->d_context[id_dongle - 1].last_left = current_time_ms()
		- c->times.t_cooldown;
	pthread_mutex_init(&c->d_context[id_dongle - 1].mutex, NULL);
	pthread_cond_init(&c->d_context[id_dongle - 1].cond, NULL);
	c->d_context[id_dongle - 1].waiting_heap
		= heap_create(c->n_workers, heap_compare);
	if (c->d_context[id_dongle - 1].waiting_heap == NULL)
		return (0);
	return (1);
}

int	create_dongles(t_compiler *c)
{
	t_d_context	*tmp;
	int			i;

	tmp = malloc(sizeof(t_d_context) * c->n_workers);
	if (tmp == NULL)
		return (0);
	i = 0;
	c->d_context = tmp;
	while (i < c->n_workers)
		tmp[i++].waiting_heap = NULL;
	while (i < c->n_workers)
	{
		if (!init_d_context(c, i, &heap_compare, compiler->n_workers))
		{
			destroy_dongles(c);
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
		pthread_mutex_destroy(&compiler->d_context[i].mutex);
		pthread_cond_destroy(&compiler->d_context[i].cond);
		heap_destroy(compiler->d_context[i].waiting_heap, NULL);
		i++;
	}
	free(compiler->d_context);
}

int	get_dongle(t_compiler *compiler, int id_worker, int id_dongle)
{
	t_d_heap_element	heap_e;
	t_d_context			*dong_c;

	dong_c = &compiler->d_context[id_dongle - 1];
	pthread_mutex_lock(&dong_c->mutex);

	// Crear funcion cool dongle.
	if (current_time_ms() < dong_c->last_left + compiler->times.t_cooldown)
		usleep(dong_c->last_left + compiler->times.t_cooldown
			- current_time_ms());
	//
	
	if (dong_c->owner == -1 && heap_peek(dong_c->waiting_heap) == NULL)
	{
		dong_c->owner = id_worker;
		pthread_mutex_unlock(&dong_c->mutex);
		return (0);
	}

	// Crear funcion Wait dongle.
	heap_e.id_worker = id_worker;
	if (compiler->scheduler == FIFO)
		heap_e.time_stamp = current_time_ms();
	else
		heap_e.time_stamp = compiler->w_context[id_worker - 1].last_compiled
			+ compiler->times.t_burnout;
	if (heap_push(dong_c->waiting_heap, &heap_e) != 0)
	{
		pthread_mutex_unlock(&dong_c->mutex);
		return (-1);
	}
	while (dong_c->owner != id_worker && compiler_is_running(compiler))
		pthread_cond_wait(
			&compiler->w_context[id_worker - 1].cond, &dong_c->mutex);
	///
	pthread_mutex_unlock(&dong_c->mutex);
	return (0);
}

int	leave_dongle(t_compiler *compiler, int id_worker, int id_dongle)
{
	t_d_heap_element	*heap_e;
	t_d_context			*dong_c;

	dong_c = &compiler->d_context[id_dongle - 1];
	pthread_mutex_lock(&dong_c->mutex);
	if (dong_c->owner != id_worker)
	{
		pthread_mutex_unlock(&dong_c->mutex);
		return (-1);
	}
	heap_e = heap_pop(dong_c->waiting_heap);
	if (heap_e == NULL)
		dong_c->owner = -1;
	else
	{
		dong_c->owner = heap_e->id_worker;
		pthread_cond_broadcast(
			&compiler->w_context[heap_e->id_worker - 1].cond);
	}
	pthread_mutex_unlock(&dong_c->mutex);
	return (0);
}
