/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   output.c                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:49:44 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/15 20:40:15 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "output.h"

void	print_message(int id_worker, char *message, long time)
{
	static pthread_mutex_t	mutex = PTHREAD_MUTEX_INITIALIZER;

	pthread_mutex_lock(&mutex);
	printf("%15ld - %5d: %s\n", time, id_worker, message);
	fflush(1);
	pthread_mutex_unlock(&mutex);
}
