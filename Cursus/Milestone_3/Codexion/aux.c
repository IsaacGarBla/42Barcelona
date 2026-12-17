/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   aux.c                                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:50:12 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 17:30:09 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "aux.h"

long	current_time_ms(void)
{
	struct timeval	tv;

	gettimeofday(&tv, NULL);
	return ((tv.tv_sec * (long) 1000)
		+ (tv.tv_usec / (long) 1000));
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
