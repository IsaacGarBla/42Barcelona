/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   workers.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:49:51 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/15 20:45:27 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "workers.h"

t_workers	*create_workers(int n_workers, t_worker_times times)
{
	t_workers	*tmp;
	int			i;

	tmp = malloc(sizeof(t_workers));
	if (tmp == NULL)
		return (NULL);
	tmp->workers_context = malloc(sizeof(t_worker_context) * n_workers);
	if (tmp->workers_context == NULL)
	{
		free(tmp);
		return (NULL);
	}
	tmp->n_workers = n_workers;
	i = 0;
	while (i < n_workers)
	{
		tmp->workers_context[i].id = i + 1;
		tmp->workers_context[i].state = WAITING_FOR_DONGLES;
		tmp->workers_context[i].last_compiled = 0;
		tmp->workers_context[i].times = times;
		pthread_mutex_init(&tmp->workers_context[i].mutex, NULL);
		pthread_cond_init(&tmp->workers_context[i].cond, NULL);
		i++;
	}
	return (tmp);
}

void	destroy_workers(t_workers *workers)
{
	free(workers->workers_context);
	free(workers);
}

void	work(t_worker_context *worker_context, t_dongle_context *first_dongle,
			t_dongle_context *second_dongle, long start_time)
{
	int	i;

	worker_context->last_compiled = current_time_ms();
	i = 0;
	while (i < worker_context->times.number_of_compiles)
	{
		// Coger dongles.
		print_message(worker_context->id, "is compiling.",
			current_time_ms() - start_time);
		usleep(worker_context->times.time_to_compile * 1000);
		worker_context->last_compiled = current_time_ms();
		// Liberar dongles.
		print_message(worker_context->id, "is debugging.",
			current_time_ms() - start_time);
		usleep(worker_context->times.time_to_debug * 1000);
		print_message(worker_context->id, "is refactoring.",
			current_time_ms() - start_time);
		usleep(worker_context->times.time_to_refactor * 1000);
	}
}
