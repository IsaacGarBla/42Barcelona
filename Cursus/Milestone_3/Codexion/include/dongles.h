/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongles.h                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42barcelona.    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 20:12:41 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 01:35:24 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <unistd.h>
#include "aux.h"
#include "compiler.h"
#include "heap.h"

typedef struct dongle_heap_element
{
	int		id_worker;
	long	time_stamp;
} t_dongle_heap_element;

int 	create_dongles(t_compiler *compiler);
void	destroy_dongles(t_compiler *compiler);