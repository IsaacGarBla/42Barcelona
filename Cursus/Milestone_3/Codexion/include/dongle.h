/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongle.h                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 20:12:41 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 17:47:06 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <unistd.h>
#include "aux.h"
#include "compiler.h"
#include "heap.h"

typedef struct d_heap_element
{
	int		id_worker;
	long	time_stamp;
}	t_d_heap_element;

int		create_dongles(t_compiler *compiler);
void	destroy_dongles(t_compiler *compiler);
int		get_dongle(t_compiler *compiler, int id_worker, int id_dongle);
int		leave_dongle(t_compiler *compiler, int id_worker, int id_dongle);