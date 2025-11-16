angular
.module('Cleep')
.component('configActuatorButton', {
    template: `
    <config-note
        cl-img-src="assets/actuator-button.png"
        cl-img-width="100px"
        cl-type="note"
        cl-note="Connect a button selecting where yellow wire is connected to your device. Other button pin can be connected to ground (0v)."
    ></config-note>
    <config-text
        cl-title="Device name" cl-model="$ctrl.name"
    ></config-text>
    <config-gpios-pins
        cl-title="Configure button" readonly="$ctrl.updateDevice" selected-gpios="$ctrl.selectedGpios"
    ></config-gpios-pins>
    <config-button
        cl-icon=""
        cl-btn-icon="plus" cl-btn-label="Add Button"
        cl-click="$ctrl.add()"
    ></config-button>
    `,
    bindings: {
        onLoading: "&",
        updateDevices: "&",
    },
    controller: function (actuatorsService, toastService) {
        const ctrl = this;
        ctrl.selectedGpios = [{gpio: null, label: "Button"}];
        ctrl.name = "";

        ctrl.add = function () {
            ctrl.onLoading(true);
            const gpio = ctrl.selectedGpios[0].gpio;
            actuatorsService.addButton(ctrl.name, gpio)
                .then(() => ctrl.updateDevices())
                .finally(() => ctrl.onLoading(false));
        };
    },
});
