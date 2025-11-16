#!/usr/bin/env python
# -*- coding: utf-8 -*-

from cleep.libs.internals.event import Event

class ActuatorsActuatorOffEvent(Event):
    """
    actuators.actuator.off event
    """

    EVENT_NAME = "actuators.actuator.off"
    EVENT_PARAMS = ["on"]

    def __init__(self, params):
        """ 
        Constructor

        Args:
            params (dict): event parameters
        """
        Event.__init__(self, params)

