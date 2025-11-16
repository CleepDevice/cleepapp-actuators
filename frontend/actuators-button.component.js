angular
.module('Cleep')
.component('configActuatorButton', {
    template: `
	<config-input
		cl-title="Device name" cl-model="$ctrl.name"
	></config-input>
    <config-gpios-pins
        cl-title="Configure button" readonly="$ctrl.updateDevice" selected-gpios="$ctrl.selectedGpios"
    ></config-gpios-pins>
	<config-button
		cl-icon=""
		cl-btn-icon="plus" cl-btn-label="Add button"
		cl-click="$ctrl.add()"
	></config-button>
    `,
    bindings: {
		onLoading: "&",
		refreshList: "&",
    },
    controller: function (actuatorsService, toastService) {
        const ctrl = this;
		ctrl.selectedGpios = [{gpio: null, label: "gpio"}];
		ctrl.name = "";

		ctrl.add = function () {
			ctrl.onLoading(true);
			const gpio = ctrl.selectedGpios[0].gpio;
			actuatorsService.addButton(ctrl.name, gpio)
				.then(function () {
					ctrl.refreshList();
					ctrl.onLoading(false);
				});
		};
    },
});
