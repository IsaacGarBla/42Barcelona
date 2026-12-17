/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   compiler.c                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:50:01 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 17:31:40 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "worker.h"
#include "dongle.h"

t_compiler	*create_compiler(int n_workers, int scheduler, t_times times)
{
	t_compiler	*tmp;

	tmp = malloc(sizeof(t_compiler));
	if (tmp == NULL)
		return (NULL);
	tmp->n_workers = n_workers;
	tmp->scheduler = scheduler;
	tmp->times = times;
	tmp->running = false;
	pthread_mutex_init(&tmp->mutex, NULL);
	if (!create_workers(tmp))
	{
		free(tmp);
		return (NULL);
	}
	if (!create_dongles(tmp))
	{
		destroy_workers(compiler);
		free(tmp);
		return (NULL);
	}
	return (tmp);
}

void	destroy_compiler(t_compiler *compiler)
{
	destroy_workers(compiler);
	destroy_dongles(compiler);
	pthread_mutex_destroy(&compiler->mutex);
}

bool	compiler_is_running(t_compiler *compiler)
{
	bool	running;

	pthread_mutex_lock(&compiler->mutex);
	running = compiler->running;
	pthread_mutex_unlock(&compiler->mutex);
	return (running);
}
