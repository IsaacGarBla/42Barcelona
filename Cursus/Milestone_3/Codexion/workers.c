/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   workers.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42barcelona.    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:49:51 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 01:57:27 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "workers.h"

int	create_workers(t_compiler *compiler)
{
	t_worker_context	*tmp;
	int					i;

	tmp = malloc(sizeof(t_worker_context) * compiler->n_workers);
	if (tmp == NULL)
		return (0);
	compiler->workers_context = tmp;
	i = 0;
	while (i < compiler->n_workers)
	{
		tmp[i].id = i + 1;
		tmp[i].state = WAITING_FOR_DONGLES;
		tmp[i].last_compiled = 0;
		tmp[i].waiting_time = 0;
		pthread_mutex_init(&tmp[i].mutex, NULL);
		pthread_cond_init(&tmp[i].cond, NULL);
		i++;
	}
	compiler->workers_context = tmp;
	return (1);
}

void	destroy_workers(t_compiler *compiler)
{
	free(compiler->workers_context);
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
