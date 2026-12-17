/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   supervisor.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/17 17:45:00 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 17:46:00 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "compiler.h"
#include "output.h"

/*
	Finds de first worked than burned out.

	Arguments:
		Te compiler.

	Retunr:
		The id_worker burned out.
		0 if there are no workers burned out.
*/
static int	check_burn_out(t_compiler *c)
{
	int	i;

	i = 0;
	while (i < c->n_workers)
	{
		pthread_mutex_lock(&c->w_context[i].mutex);
		if (c->w_context[i].last_compiled
			+ c->times.t_burnout <= current_time_ms())
		{
			pthread_mutex_unlock(&c->w_context[i].mutex);
			return (i + 1);
		}
		pthread_mutex_unlock(&c->w_context[i].mutex);
		i++;
	}
	return (0);
}

static bool	finish_compiling(t_compiler *c)
{
	int	i;

	i = 0;
	while (i < c->n_workers)
	{
		pthread_mutex_lock(&c->w_context[i].mutex);
		if (c->w_context[i].n_compiling < c->times.n_compilations)
		{
			pthread_mutex_unlock(&c->w_context[i].mutex);
			return (false);
		}
		pthread_mutex_unlock(&c->w_context[i].mutex);
		i++;
	}
	return (true);
}

int	supervisor(t_compiler *c)
{
	int	id_burned_out;

	while (true)
	{
		id_burned_out = check_burn_out(c);
		if (id_burned_out != 0)
		{
			print_message(id_burned_out, "burned out.",
				current_time_ms() - c->times.start_time);
			return (-1);
		}
		if (finish_compiling(c))
			return (-1);
		usleep(c->times.max_t_to_stop * 1000);
	}
}
