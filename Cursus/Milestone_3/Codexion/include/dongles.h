/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongles.h                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 20:12:41 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/15 20:17:46 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <pthread.h>
#include <unistd.h>
#include "aux.h"
#include "heap.h"

typedef enum e_dongle_state
{
	FREE,
	BUSY,
	COOLING
}	t_dongle_state;

typedef struct dongle_context
{
	int				id;
	t_dongle_state	state;
	long			dongle_cooldown;
	pthread_cond_t	cond;
	pthread_mutex_t	mutex;
	t_heap			*waiting_heap;

}	t_dongle_context;

typedef struct dongles
{
	int					n_dongles;
	t_dongle_context	*dongles_context;
}	t_dongles;

t_dongles	*create_dongles(int n_dongles, long dongle_cooldown,
				int (*heap_compare)(const void *, const void *));
void		destroy_dongles_context(t_dongles *dongles);