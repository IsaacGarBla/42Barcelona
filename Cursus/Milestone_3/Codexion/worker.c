/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   worker.c                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:49:51 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 17:34:45 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "worker.h"

int	create_workers(t_compiler *compiler)
{
	t_w_context	*tmp;
	int			i;

	tmp = malloc(sizeof(t_w_context) * compiler->n_workers);
	if (tmp == NULL)
		return (0);
	compiler->w_context = tmp;
	i = 0;
	while (i < compiler->n_workers)
	{
		tmp[i].id = i + 1;
		tmp[i].state = WAITING_FOR_DONGLES;
		tmp[i].n_compiling = 0;
		tmp[i].last_compiled = current_time_ms();
		pthread_mutex_init(&tmp[i].mutex, NULL);
		pthread_cond_init(&tmp[i].cond, NULL);
		i++;
	}
	compiler->w_context = tmp;
	return (1);
}

void	destroy_workers(t_compiler *compiler)
{
	int	i;

	i = 0;
	while (i < compiler->n_workers)
	{
		pthread_mutex_destroy(&compiler->d_context[i].mutex);
		pthread_cond_destroy(&compiler->d_context[i].cond);
		i++;
	}
	free(compiler->w_context);
}

void	wasting_time(t_compiler *compiler, long time_ms)
{
	while (time_ms > compiler->times.max_t_to_stop)
	{
		usleep(compiler->times.max_t_to_stop * 1000);
		if (!compiler_is_running(compiler))
			return ;
		time_ms -= compiler->times.max_t_to_stop;
	}
	usleep(time_ms * 1000);
}

void	work(t_compiler *compiler, int id_worker)
{
	int	first_d;
	int	second_d;

	first_d = first_dongle(id_worker, compiler->n_workers);
	second_d = second_dongle(id_worker, compiler->n_workers);
	while (compiler_is_running(compiler))
	{
		get_dongle(compiler, id_worker, first_d);
		if (!compiler_is_running(compiler))
			break ;
		get_dongle(compiler, id_worker, second_d);
		if (!compiler_is_running(compiler))
			break ;
		print_message(id_worker, "is compiling.",
			current_time_ms() - compiler->times.start_time);
		pthread_mutex_lock(&compiler->w_context[id_worker - 1].mutex);
		compiler->w_context[id_worker - 1].last_compiled = current_time_ms();
		compiler->w_context[id_worker - 1].n_compiling++;
		pthread_mutex_unlock(&compiler->w_context[id_worker - 1].mutex);
		wasting_time(compiler, compiler->times.t_compile);
		leave_dongle(compiler, id_worker, first_d);
		leave_dongle(compiler, id_worker, second_d);
		if (!compiler_is_running(compiler))
			break ;
		print_message(id_worker, "is debugging.",
			current_time_ms() - compiler->times.start_time);
		wasting_time(compiler, compiler->times.t_debug);
		if (!compiler_is_running(compiler))
			break ;
		print_message(id_worker, "is refactoring.",
			current_time_ms() - compiler->times.start_time);
		wasting_time(compiler, compiler->times.t_refactor);
	}
}
