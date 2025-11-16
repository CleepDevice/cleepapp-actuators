angular
.module('Cleep')
.service('actuatorsService', ['$rootScope', 'rpcService', 'cleepService',
function($rootScope, rpcService, cleepService) {
    var self = this;

    self.deleteActuator = function(uuid) {
        return rpcService.sendCommand('delete_actuator', 'actuators', { uuid });
    };

    self.addLed = function(name, gpio, inverted) {
        return rpcService.sendCommand('add_led', 'actuators', {
            name, gpio, inverted
        });
    };

    self.addRelay = function(name, gpio, link, inverted) {
        return rpcService.sendCommand('add_relay', 'actuators', {
            name, gpio, link, inverted
        });
    };

    self.addButton = function(name, gpio) {
        return rpcService.sendCommand('add_button', 'actuators', {
            name, gpio
        });
    };

    self.turnOn = function(uuid) {
        return rpcService.sendCommand('turn_on', 'actuators', { device_uuid: uuid });
    };

    self.getDevice = function(uuid) {
        const devices = cleepService.getModuleDevices('actuators');
        return devices.find((device) => device.uuid === uuid);
    };

    self.getActuatorByGpio = function(uuid) {
        const devices = cleepService.getModuleDevices('actuators');
        return devices.find((device) => device.gpio?.uuid === uuid);
    };

    self.getRelays = function() {
        const devices = cleepService.getModuleDevices('actuators');
        return devices.filter((device) => device.type === 'actuatorrelay');
    };

    self.updateActuatorOnState = function(gpioUuid, onState) {
        const actuator = self.getActuatorByGpio(gpioUuid);
        if (!actuator) {
            return;
        }
        actuator.on = onState;
    };

    // sync actuators "on" state with gpio
    $rootScope.$on('gpios.gpio.on', (event, uuid, params) => {
        self.updateActuatorOnState(uuid, true);
    });
    $rootScope.$on('gpios.gpio.off', (event, uuid, params) => {
        self.updateActuatorOnState(uuid, false);
    });
}]);
