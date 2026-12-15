/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongles.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:50:19 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/15 20:39:05 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "dongles.h"

static int	init_heaps(t_dongles *dongles,
				int (*heap_compare)(const void *, const void *))
{
	int	i;

	i = 0;
	while (i < dongles->n_dongles)
	{
		dongles->dongles_context[i].waiting_heap
			= heap_create(dongles->n_dongles, heap_compare);
		if (dongles->dongles_context[i].waiting_heap == NULL)
			return (0);
		i++;
	}
	return (1);
}

t_dongles	*create_dongles(int n_dongles, long dongle_cooldown,
				int (*heap_compare)(const void *, const void *))
{
	t_dongles	*tmp;
	int			i;

	tmp = malloc(sizeof(t_dongles));
	if (tmp == NULL)
		return (NULL);
	tmp->dongles_context = malloc(sizeof(t_dongle_context) * n_dongles);
	if (tmp->dongles_context == NULL)
	{
		free(tmp);
		return (NULL);
	}
	tmp->n_dongles = n_dongles;
	i = 0;
	while (i < n_dongles)
	{
		tmp->dongles_context[i].id = i + 1;
		tmp->dongles_context[i].state = FREE;
		tmp->dongles_context[i].dongle_cooldown = dongle_cooldown;
		pthread_mutex_init(&tmp->dongles_context[i].mutex, NULL);
		pthread_cond_init(&tmp->dongles_context[i].cond, NULL);
		tmp->dongles_context[i].waiting_heap = NULL;
		i++;
	}
	if (!init_heaps(tmp, heap_compare))
	{
		destroy_dongles_context(tmp);
		return (NULL);
	}
	return (tmp);
}

void	destroy_dongles_context(t_dongles *dongles)
{
	int	i;

	i = 0;
	while (i < dongles->n_dongles)
	{
		heap_destroy(dongles->dongles_context[i].waiting_heap, NULL);
		i++;
	}
	free(dongles->dongles_context);
	free(dongles);
}
