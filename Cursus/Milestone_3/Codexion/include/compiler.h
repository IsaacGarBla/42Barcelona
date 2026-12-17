/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   compiler.h                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 23:30:28 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 17:46:37 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <pthread.h>
#include <stdlib.h>
#include <stdbool.h>

typedef struct times
{
	long	t_compile;
	long	t_debug;
	long	t_refactor;
	long	n_compilations;
	long	t_burnout;
	long	t_cooldown;
	long	start_time;
	long	max_t_to_stop;
}	t_times;

typedef enum e_worker_state
{
	COMPILING,
	DEBUGGIN,
	REFACTORING,
	WAITING_FOR_DONGLES
}	t_worker_state;

typedef struct w_context
{
	int				id;
	t_worker_state	state;
	int				n_compiling;
	long			last_compiled;
	pthread_cond_t	cond;
	pthread_mutex_t	mutex;
}	t_w_context;

typedef enum e_d_state
{
	FREE,
	BUSY,
	COOLING
}	t_d_state;

typedef enum e_d_positon
{
	LEFT,
	RIGHT
}	t_d_positon;

typedef struct d_context
{
	int				id;
	int				owner;
	pthread_cond_t	cond;
	pthread_mutex_t	mutex;
	t_heap			*waiting_heap;
	long			last_left;

}	t_d_context;

typedef enum e_scheduler
{
	FIFO,
	EDF
}	t_scheduler;

typedef struct compiler
{
	t_w_context			*w_context;
	t_d_context			*d_context;
	t_times				times;
	t_scheduler			scheduler;
	int					n_workers;
	bool				running;
	pthread_mutex_t		mutex;
}	t_compiler;

t_compiler	*create_compiler(int n_workers, int scheduler, t_times times);
void		destroy_compiler(t_compiler *compiler);
bool		compiler_is_running(t_compiler *compiler);