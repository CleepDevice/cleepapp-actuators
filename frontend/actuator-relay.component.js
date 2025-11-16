angular
.module('Cleep')
.component('configActuatorRelay', {
    template: `
    <config-note
        cl-img-src="assets/actuator-relay.png"
        cl-img-width="100px"
        cl-type="note"
        cl-note="Connect a relay selecting where yellow wire is connected to your device.<br/>Relay requires power to work, so connect 5v (or 3.3 according to your relay) to the + and a ground pin to the ground (0v)."
    ></config-note>
    <config-text
        cl-title="Device name" cl-model="$ctrl.name"
    ></config-text>
    <config-checkbox
        cl-title="Relay state is inverted"
        cl-sutitle="In some case the relay state is inverted (on instead of off and vice versa)"
        cl-model="$ctrl.inverted"
    ></config-checkbox>
    <config-select
        cl-title="Link with other relay"
        cl-subtitle="A link between 2 relays ensures both relays cannot be on at the same time"
        cl-empty="No relay to link to"
        cl-options="$ctrl.relays" cl-model="$ctrl.link"
    ></config-select>
    <config-gpios-pins
        cl-title="Configure relay" selected-gpios="$ctrl.selectedGpios"
    ></config-gpios-pins>
    <config-button
        cl-icon=""
        cl-btn-icon="plus" cl-btn-label="Add relay"
        cl-click="$ctrl.add()"
    ></config-button>
    `,
    bindings: {
        onLoading: "&",
        updateDevices: "&",
    },
    controller: function ($scope, actuatorsService, toastService) {
        const ctrl = this;
        ctrl.selectedGpios = [{gpio: null, label: "gpio"}];
        ctrl.name = "";
        ctrl.relays = [];
        ctrl.link = undefined;
        ctrl.inverted = false;

        ctrl.$onInit = function() {
            ctrl.updateRelays();
        };

        ctrl.updateRelays = function() {
            const relays = actuatorsService.getRelays();
            ctrl.relays.splice(0, ctrl.relays.length);
            for (const relay of relays) {
                ctrl.relays.push({
                    label: relay.name,
                    value: relay.uuid,
                });
            }
        };

        ctrl.clearForm = function () {
            $scope.$broadcast('refresh-gpios');
            ctrl.selectedGpios.gpio = null;
            ctrl.name = "";
            ctrl.link = undefined;
            ctrl.inverted = false;
        };

        ctrl.add = function () {
            ctrl.onLoading(true);
            const gpio = ctrl.selectedGpios[0].gpio;
            actuatorsService.addRelay(ctrl.name, gpio, ctrl.link, ctrl.inverted)
                .then(() => {
                    ctrl.updateDevices();
                    ctrl.updateRelays();
                    ctrl.clearForm();
                    toastService.success("Relay added");
                })
                .finally(() => ctrl.onLoading(false));
        };
    },
});
