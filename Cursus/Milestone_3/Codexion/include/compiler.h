/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   compiler.h                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42barcelona.    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 23:30:28 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 01:41:24 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <pthread.h>
#include <stdlib.h>

typedef struct times
{
	long	time_to_compile;
	long	time_to_debug;
	long	time_to_refactor;
	long	number_of_compiles;
	long	time_to_burnout;
	long	time_to_cooldown;
	long	start_time;
}	t_times;

typedef enum e_worker_state
{
	COMPILING,
	DEBUGGIN,
	REFACTORING,
	WAITING_FOR_DONGLES
}	t_worker_state;

typedef struct worker_context
{
	int				id;
	t_worker_state	state;
	long			last_compiled;
	pthread_cond_t	cond;
	pthread_mutex_t	mutex;
	long			waiting_time;
}	t_worker_context;

typedef enum e_dongle_state
{
	FREE,
	BUSY,
	COOLING
}	t_dongle_state;

typedef struct dongle_context
{
	int				id;
	int				owner;
	t_dongle_state	state;
	pthread_cond_t	cond;
	pthread_mutex_t	mutex;
	t_heap			*waiting_heap;

}	t_dongle_context;

typedef enum e_scheduler
{
	FIFO,
	EDF
} t_scheduler;

typedef struct compiler 
{
	t_worker_context	*workers_context;
	t_dongle_context	*dongles_context;
	t_times				times;
	t_scheduler			scheduler;
	int					n_workers;
}	t_compiler;
