angular
.module('Cleep')
.component('configActuatorLed', {
    template: `
    <config-note
        cl-img-src="assets/actuator-led.png"
        cl-img-width="100px"
        cl-type="note"
        cl-note="Connect a LED selecting where yellow wire is connected to your device. Other button pin can be connected to ground (0v).<br/>Don't forget to add a resitor (around 220ohms is perfect) to protect the LED.<br/><b>Take care of LED direction</b>: the flat side must be connected to ground."
    ></config-note>
    <config-text
        cl-title="Device name" cl-model="$ctrl.name"
    ></config-text>
    <config-checkbox
        cl-title="Relay state is inverted"
        cl-sutitle="In some case the relay state is inverted (on instead of off and vice versa)"
        cl-model="$ctrl.inverted"
    ></config-checkbox>
    <config-gpios-pins
        cl-title="Configure LED" readonly="$ctrl.updateDevice" selected-gpios="$ctrl.selectedGpios"
    ></config-gpios-pins>
    <config-button
        cl-icon=""
        cl-btn-icon="plus" cl-btn-label="Add LED"
        cl-click="$ctrl.add()"
    ></config-button>
    `,
    bindings: {
        onLoading: "&",
        updateDevices: "&",
    },
    controller: function (actuatorsService, toastService) {
        const ctrl = this;
        ctrl.selectedGpios = [{gpio: null, label: "LED"}];
        ctrl.name = "";

        ctrl.add = function () {
            ctrl.onLoading(true);
            const gpio = ctrl.selectedGpios[0].gpio;
            actuatorsService.addLed(ctrl.name, gpio)
                .then(() => ctrl.updateDevices())
                .finally(() => ctrl.onLoading(false));
        };
    },
});
