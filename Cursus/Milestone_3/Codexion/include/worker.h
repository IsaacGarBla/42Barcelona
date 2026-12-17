/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   worker.h                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 20:19:56 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 12:14:30 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "compiler.h"
#include "output.h"
#include <stdlib.h>
#include "aux.h"
#include "dongle.h"

int		create_workers(t_compiler *compiler);
void	destroy_workers(t_compiler *compiler);
void	worker(t_compiler *compiler, int id_worker);