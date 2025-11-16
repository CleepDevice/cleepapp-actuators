#!/usr/bin/env python
# -*- coding: utf-8 -*-

from cleep.libs.internals.event import Event

class ActuatorsActuatorOnEvent(Event):
    """
    actuators.actuator.on event
    """

    EVENT_NAME = "actuators.actuator.on"
    EVENT_PARAMS = ["on"]

    def __init__(self, params):
        """ 
        Constructor

        Args:
            params (dict): event parameters
        """
        Event.__init__(self, params)

