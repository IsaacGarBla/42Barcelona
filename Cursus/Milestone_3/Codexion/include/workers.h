/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   workers.h                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 20:19:56 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/15 20:23:37 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <pthread.h>
#include <unistd.h>
#include "output.h"
#include "aux.h"
#include "dongles.h"

typedef enum e_worker_state
{
	COMPILING,
	DEBUGGIN,
	REFACTORING,
	WAITING_FOR_DONGLES
}	t_worker_state;

typedef struct worker_times
{
	long	time_to_compile;
	long	time_to_debug;
	long	time_to_refactor;
	long	number_of_compiles;
	long	time_to_burnout;
}	t_worker_times;

typedef struct worker_context
{
	int				id;
	t_worker_state	state;
	t_worker_times	times;
	long			last_compiled;
	pthread_cond_t	cond;
	pthread_mutex_t	mutex;
}	t_worker_context;

typedef struct workers
{
	int					n_workers;
	t_worker_context	*workers_context;
}	t_workers;

t_workers	*create_workers(int n_workers, t_worker_times times);
void		destroy_workers(t_workers *workers);
void		work(t_worker_context *worker_context,
				t_dongle_context *first_dongle,
				t_dongle_context *second_dongle,
				long start_time);