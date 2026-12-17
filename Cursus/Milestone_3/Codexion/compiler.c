/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   compiler.c                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42barcelona.    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:50:01 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 01:56:43 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "compiler.h"
#include "workers.h"
#include "dongles.h"


t_compiler *create_compiler(int n_workers, int scheduler, t_times times)
{
	t_compiler	*tmp;

	tmp = malloc(sizeof(t_compiler));
	if (tmp == NULL)
		return (NULL);
	tmp->n_workers = n_workers;
	tmp->scheduler = scheduler;
	tmp->times = times;
	if (!create_workers(tmp))
	{
		free(tmp);
		return (NULL);
	}
	if (!create_dongles(tmp))
	{
		free(tmp);
		return (NULL);
	}
	return (tmp);
}

void	destroy_compiler(t_compiler *compiler)
{
	destroy_workers(compiler);
	destroy_dongles(compiler);
}








/*
	Calculares the dobgle id that the worker
	has to get first. 

	Parameters:
		id_worker - id of the worker.
		n_dongles - total number of dongles.
	
	Return:
		id_dongle to get first.
		If id_worker is even, it takes left dongle first.
		Otherwise, it takes	right dongle firts.
*/
int	first_dongle(int id_worker, int n_dongles)
{
	if (id_worker % 2 == 0)
		return (id_worker);
	if (id_worker == 1)
		return (n_dongles);
	else
		return (id_worker - 1);
}

/*
	Calculares the dobgle id that the worker
	has to get second. 

	Parameters:
		id_worker - id of the worker.
		n_dongles - total number of dongles.
	
	Return:
		id_dongle to get first.
		If id_worker is odd, it takes left dongle second.
		Otherwise, it takes	right dongle second.
*/
int	second_dongle(int id_worker, int n_dongles)
{
	if (id_worker % 2 != 0)
		return (id_worker);
	if (id_worker == 1)
		return (n_dongles);
	else
		return (id_worker - 1);
}
