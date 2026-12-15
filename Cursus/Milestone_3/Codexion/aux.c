/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   aux.c                                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: igarcia- <igarcia-@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/15 19:50:12 by igarcia-          #+#    #+#             */
/*   Updated: 2026/12/15 20:25:23 by igarcia-         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "aux.h"

long	current_time_ms(void)
{
	struct timeval	tv;

	gettimeofday(&tv, NULL);
	return ((tv.tv_sec * (long) 1000)
		+ (tv.tv_usec / (long) 1000));
}
