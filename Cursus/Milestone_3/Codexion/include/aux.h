/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   aux.h                                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 20:10:32 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/17 11:57:28 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <unistd.h>
#include <sys/time.h>

long	current_time_ms(void);
int		first_dongle(int id_worker, int n_dongles);
int		second_dongle(int id_worker, int n_dongles);