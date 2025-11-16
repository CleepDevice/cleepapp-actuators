#!/usr/bin/env python
# -*- coding: utf-8 -*-

from cleep.exception import MissingParameter, InvalidParameter, CommandError
from cleep.core import CleepModule
from cleep.common import CATEGORIES

class Actuators(CleepModule):
    """
    Actuator application
    """
    MODULE_AUTHOR = "Cleep"
    MODULE_VERSION = "1.0.0"
    MODULE_DEPS = ["gpios"]
    MODULE_DESCRIPTION = "Handle actuators"
    MODULE_LONGDESCRIPTION = "Allows to handle easily actuators on your device"
    MODULE_TAGS = ["relay", "button"]
    MODULE_CATEGORY = CATEGORIES.APPLICATION
    MODULE_URLINFO = "https://github.com/CleepDevice/cleepapp-actuators"
    MODULE_URLHELP = None
    MODULE_URLSITE = None
    MODULE_URLBUGS = "https://github.com/CleepDevice/cleepapp-actuators/issues"

    MODULE_CONFIG_FILE = 'actuators.conf'
    DEFAULT_CONFIG = {}

    def __init__(self, bootstrap, debug_enabled):
        """
        Constructor

        Args:
            bootstrap (dict): bootstrap objects
            debug_enabled: debug status
        """
        CleepModule.__init__(self, bootstrap, debug_enabled)

        self.turn_on_event = self._get_event("actuators.actuator.on")
        self.turn_off_event = self._get_event("actuators.actuator.off")

    def _configure(self):
        """
        Configure module.
        Use this function to configure your variables and local stuff that is not blocking.
        At this time other applications are not started and all your command requests will fail.
        """
        pass

    def _on_start(self):
        """
        Start module
        """
        # sync actuators "on" states with gpios
        actuators = self._get_devices()
        for actuator in actuators.values():
            if "on" not in actuator:
                continue

            gpio_uuid = actuator["gpio"].get("uuid")
            gpio_on = self.__send_command_to_gpios("is_on", { "device_uuid": gpio_uuid })
            self.logger.debug("Gpios app 'on' state for gpio '%s': %s", gpio_uuid, gpio_on)

            if gpio_on is None:
                continue
            if actuator["on"] != gpio_on:
                self.logger.info("Update actuator 'on' state unsync from gpios app")
                actuator["on"] = gpio_on
                self._update_device(actuator["uuid"], actuator)

    def _on_stop(self):
        """
        Stop module
        Use this function to stop your tasks and close your external connections.
        """
        pass

    def on_event(self, event):
        """
        Event received

        Args:
            event (MessageRequest): event data
        """
        self.logger.trace("Received event: %s", event)
        if event.get("event") == "gpios.gpio.on":
            self._update_actuator_on_event(event.get("device_id"), True)

        if event.get("event") == "gpios.gpio.off":
            self._update_actuator_on_event(event.get("device_id"), False)

    def _update_actuator_on_event(self, gpio_uuid, on):
        """
        Update actuator "on" state on gpios event

        Args:
            actuator (dict): actuator data
            on (bool): on state

        Returns:
            bool: True if actuator updated successfully
        """
        actuator = self._get_actuator_from_gpio(gpio_uuid)
        if not actuator:
            self.logger.debug("Actuator not found with gpio uuid %s", gpio_uuid)
            return

        actuator["on"] = on
        if not self._update_device(actuator.get("uuid"), actuator):
            return False

        send_event = self.turn_on_event if on else self.turn_off_event
        send_event.send(device_id=actuator.get('uuid'), params={"on": on})

        return True

    def delete_actuator(self, uuid):
        """
        Delete actuator

        Args:
            uuid (str): Actuator uuid

        Returns:
            bool: True if deleted successfully
        """
        self._check_parameters(
            [
                { "uuid": "uuid", "value": uuid, "type": str, "empty": False, "none": False },
            ]
        )

        device = self._get_device(uuid)
        if not device:
            raise CommandError("Actuator not found")

        gpio_device = device.get("gpio")
        if gpio_device:
            self.__delete_gpio_in_gpios(gpio_device)

        device_link = device.get("link")
        if device_link:
            link_removed = self.__remove_link(device_link)
            self.logger.info("Actuator link with '%s' deleted", device_link)

        return self._delete_device(device.get("uuid"))

    def __remove_link(self, link_uuid):
        """
        Get linked

        Args:
            link_uuid: linked device uuid

        Returns:
            bool: True if link successfully removed
        """
        device = self._get_device(link_uuid)
        if not device:
            return False

        device["link"] = None

        return self._update_device(link_uuid, device)

    def add_led(self, name, gpio, inverted=False):
        """
        Add LED

        Args:
            name (str): Actuator name
            gpio (str): LED gpio (GPIOX)
            inverted (bool): True to invert gpio state (default False)

        Returns:
            dict: actuator device
        """
        self._check_parameters(
            [
                { "name": "name", "value": name, "type": str, "empty": False, "none": False },
                { "name": "gpio", "value": gpio, "type": str, "empty": False, "none": False },
                { "name": "inverted", "value": inverted, "type": bool, "none": False },
            ]
        )

        gpio_data = self.__save_gpio_in_gpios(name, gpio, "output", inverted)
        actuator = {
            "type": "actuatorled",
            "name": name,
            "gpio": gpio_data,
            "on": False,
        }
        if not self._add_device(actuator):
            raise CommandError("Unable to save LED actuator")
        return actuator

    def add_relay(self, name, gpio, link=None, inverted=False):
        """
        Add LED

        Args:
            name (str): Actuator name
            gpio (str): Relay gpio (GPIOX)
            link (str): Linked relay device uuid (defaults to None)
            inverted (bool): True to invert gpio state (default False)

        Returns:
            dict: actuator device
        """
        self._check_parameters(
            [
                { "name": "name", "value": name, "type": str, "empty": False, "none": False },
                { "name": "gpio", "value": gpio, "type": str, "empty": False, "none": False },
                { "name": "link", "value": link, "type": str, "empty": True, "none": True},
                { "name": "inverted", "value": inverted, "type": bool, "none": False },
            ]
        )

        # check linked actuator
        if link:
            linked_device = self._get_device(link)
            if not linked_device:
                raise CommandError(f"Linked {link} actuator does not exist")
            if linked_device.get("type") != "actuatorrelay":
                raise CommandError(f"Linked {link} actuator must be a relay")

        gpio_data = self.__save_gpio_in_gpios(name, gpio, "output", inverted)
        actuator = {
            "type": "actuatorrelay",
            "name": name,
            "gpio": gpio_data,
            "on": False,
            "link": link,
        }
        new_actuator = self._add_device(actuator)
        if not new_actuator:
            raise CommandError("Unable to save relay actuator")

        # update other relay if link specified
        if linked_device:
            linked_device["link"] = new_actuator.get("uuid")
            self._update_device(linked_device.get("uuid"), linked_device)

        return actuator

    def add_button(self, name, gpio, inverted=False):
        """
        Add button

        Args:
            name (str): Actuator name
            gpio (str): Button gpio (GPIOX)
            inverted (bool): True to invert gpio state (default False)

        Returns:
            dict: actuator device
        """
        self._check_parameters(
            [
                { "name": "name", "value": name, "type": str, "empty": False, "none": False },
                { "name": "gpio", "value": gpio, "type": str, "empty": False, "none": False },
                { "name": "inverted", "value": inverted, "type": bool, "none": False },
            ]
        )

        gpio_data = self.__save_gpio_in_gpios(name, gpio, "input", inverted)
        actuator = {
            "type": "actuatorbutton",
            "name": name,
            "gpio": gpio_data,
            "on": False,
        }
        if not self._add_device(actuator):
            raise CommandError("Unable to save button actuator")
        return actuator

    def turn_on(self, uuid):
        """
        Turn on actuator

        Args:
            uuid (str): Actuator uuid
        """
        device = self._get_device(uuid)
        if not device:
            raise CommandError("Actuator not found")

        gpio = device.get("gpio", {})
        if gpio.get("mode") != "output":
            raise CommandError("Actuator cannot be turned on (not output)")

        # link protection
        if device.get("link"):
            linked_device = self._get_device(device.get("link"))
            self._link_protection(device, linked_device)

        gpio_uuid = gpio.get("uuid")
        params = {
            "device_uuid": gpio_uuid
        }
        self.__send_command_to_gpios("turn_on", params, f"Unable to turn on gpio {gpio_uuid} from actuator {uuid}")

        device["on"] = True
        self._update_device(uuid, device)

        self.turn_on_event.send(device_id=device.get('uuid'), params={"on": True})

        return True

    def turn_off(self, uuid):
        """
        Turn off actuator

        Args:
            uuid (str): Actuator uuid
        """
        device = self._get_device(uuid)
        if not device:
            raise CommandError("Actuator not found")

        gpio = device.get("gpio", {})
        if gpio.get("mode") != "output":
            raise CommandError("Actuator cannot be turned off (not output)")

        gpio_uuid = gpio.get("uuid")
        params = {
            "device_uuid": gpio_uuid
        }
        self.__send_command_to_gpios("turn_off", params, f"Unable to turn on gpio {gpio_uuid} from actuator {uuid}")

        device["on"] = False
        self._update_device(uuid, device)

        self.turn_off_event.send(device_id=device.get('uuid'), params={"on": False})

        return True

    def _link_protection(self, triggered_relay, linked_relay):
        """
        Make sure linked actuator is turned off before turning on the triggered actuator

        Args:
            triggered_relay (dict): triggered relay
            linked_relay (dict): linked relay
        """
        relay_statuses = []
        for relay in [triggered_relay, linked_relay]:
            relay_gpio = relay.get("gpio", {}).get("gpio")
            if not relay_gpio:
                self.logger.error("Cannot find gpio info for relay %s", relay)
                return

            params = {
                "gpio": relay_gpio
            }
            is_relay_on = self.__send_command_to_gpios("is_gpio_on", params, f"Unable to get gpio '{relay_gpio}' status")
            self.logger.debug("Relay gpio '%s' status: %s", relay_gpio, is_relay_on)

            relay_statuses.append(is_relay_on)
        self.logger.debug("Relay statuses: %s", relay_statuses)

        if relay_statuses[0] != relay_statuses[1]:
            # relays will be on at the same time, linked relay must be turned off
            self.turn_off(linked_relay.get("uuid"))

    def _get_actuator_from_gpio(self, gpio_uuid):
        """
        Get actuator device from gpio uuid

        Args:
            gpio_uuid (str): Gpio uuid

        Returns:
            dict: actuator device or None if not found
        """
        actuators = self._get_devices()
        for actuator in actuators.values():
            gpio = actuator.get("gpio")
            if not gpio:
                continue
            
            if gpio.get("uuid") == gpio_uuid:
                return actuator

        return None

    def __save_gpio_in_gpios(self, actuator_name, gpio, mode, inverted=False):
        """
        Save gpio in gpios app

        Args:
            actuactor_name (str): Actuator name
            gpio (str): Gpio (GPIOX)
            mode (str): Gpio mode (INPUT|OUTPUT)
            inverted (bool): True to revert gpio state (default False)

        Returns:
            dict: Gpio device
        """
        params = {
            "name": f"actuator_{actuator_name}_{gpio}",
            "gpio": gpio,
            "mode": mode,
            "keep": False,
            "inverted": inverted,
        }
        return self.__send_command_to_gpios("add_gpio", params, f"Unable to add actuator {actuator_name} on {gpio}")

    def __delete_gpio_in_gpios(self, gpio):
        """
        Delete specified gpio in gpios app

        Args:
            gpio (dict): Gpio data as returned by gpios app

        Returns:
            bool: True if gpio deleted successfully
        """
        params = {
            "device_uuid": gpio.get("uuid")
        }
        if self.__send_command_to_gpios("delete_gpio", params, None, f"Unable to delete actuator on '{gpio}'") is None:
            return False
        return True

    def __send_command_to_gpios(self, command, params, error_msg=None, warn_msg='Warning'):
        """
        Send command to gpios app

        Args:
            command (str): Gpio app command name
            params (dict): Gpio app command parameters
            error_msg (str): Command error message if error occured. Command error will be appended to message
                             If None error will be logged as warning (default) and warn_msg will be logged
            warn_msg (str): Log warning message if error_msg is not specified (default 'warning')

        Returns:
            dict: command response or None if handle_error is None and error occured

        Raises:
            CommandError: raised if error occured
        """
        resp = self.send_command(command, "gpios", params)
        if resp.error:
            if error_msg is None:
                self.logger.warning(f"{warn_msg}: {resp.error}")
                return None
            else:
                self.logger.error(f"{error_msg}: {resp.error}")
                raise CommandError(resp.message)
        
        return resp.data

