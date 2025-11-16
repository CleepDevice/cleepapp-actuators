/**
 * Actuator config component
 * Handle actuator application configuration
 * If your application doesn't need configuration page, delete this file and its references into desc.json
 */
angular
.module('Cleep')
.directive('actuatorsConfigComponent', ['$rootScope', 'cleepService', 'toastService', 'actuatorsService',
function($rootScope, cleepService, toastService, actuatorsService) {

    var actuatorsConfigController = function($scope) {
        const self = this;
        self.config = {};
        self.actuators = [];
        self.actuatorTypes = [
            { label: "Button", value: "button" },
            { label: "LED", value: "led" },
            { label: "Relay", value: "relay" },
        ];
        self.actuator = self.actuatorTypes[0].value;
        self.tabs = [
            { id: 'list', label: 'Actuators' },
            { id: 'add', label: 'Add Actuator' },
        ];
        self.actuatorsListSelection = [];

        self.$onInit = function() {
            cleepService.getModuleConfig('actuators');
            self.fillActuators();
        };

        self.fillActuators = function() {
            const devices = cleepService.getModuleDevices('actuators');

            const actuators = [];
            for (const device of devices) {
                const subtitle = `Type ${device.type.replace('actuator', '')} connected on ${device.gpio.gpio}`
                actuators.push({
                    title: device.name,
                    subtitle,
                    icon: self.getDeviceIcon(device),
                    clicks: [
                        {
                            icon: 'delete',
                            tooltip: 'Delete',
                            click: self.deleteActuator,
                            meta: { uuid: device.uuid },
                        },
                    ]
                });
            }
            self.actuators = actuators;
        };

        self.getDeviceIcon = function(device) {
            switch (device.type) {
                case 'actuatorled':
                    return 'led-outline';
                case 'actuatorrelay':
                    return 'link-box-outline';
                case 'actuatorbutton':
                    return 'toggle-switch-off-outline'
                default:
                    return undefined;
            }
        };

        self.updateDevices = function() {
            return cleepService.reloadDevices()
                .then(() => {
                    self.fillActuators();
                });
        };

        self.onActuatorsSelected = function(selections) {
            self.actuatorsListSelection = selections;
        };

        self.deleteActuator = function(uuid) {
            actuatorsService.deleteActuator(uuid)
                .then((resp) => {
                    if (resp.data === true) {
                        toastService.success('Actuator deleted');
                        self.updateDevices();
                    }
                });
        };
    };

    return {
        templateUrl: 'actuators.config.html',
        replace: true,
        scope: true,
        controller: actuatorsConfigController,
        controllerAs: '$ctrl',
    };
}]);
