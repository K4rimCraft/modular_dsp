from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode
from NodeGraphQt import NodeBaseWidget
import numpy as np
from GUI.slider_lineedit_widget import SliderLineEditWidget
from src.DSP.modulation import (
    angle_modulate,
    am_modulate,
    ssb_modulate_with_arbitrary_carrier,
    ask_modulate,
    fsk_modulate,
    psk_modulate,
)
import src.globalVar as gbl


class MyCustomWidget(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)

        self.combo = QtWidgets.QComboBox()
        self.combo.addItems(
            [
                "DSB-TC",
                "DSB-SC",
                "PM",
                "FM",
                "SSB (USB)",
                "SSB (LSB)",
                "ASK",
                "FSK",
                "PSK (BPSK)",
                "PSK (QPSK)",
            ]
        )
        self.combo.setToolTip("Select a modulation type")
        self.combo.setCurrentText("DSB-TC")
        self.combo.setStyleSheet("font-size: 16px;")

        self.label1 = QtWidgets.QLabel("Modulation Index/Deviation:")
        self.label1.setStyleSheet("font-size: 16px;")
        self.slider1 = SliderLineEditWidget(
            init=0.5,
            minimum=0,
            maximum=10,
            tooltip="Adjust parameter (0 to 10)",
            resolution=100,
        )

        self.label2 = QtWidgets.QLabel("Amplitude:")
        self.label2.setStyleSheet("font-size: 16px;")
        self.slider2 = SliderLineEditWidget(
            init=1.0,
            minimum=0,
            maximum=20,
            tooltip="Adjust amplitude (0 to 20)",
            resolution=100,
        )

        self.label3 = QtWidgets.QLabel("Delta Phi Max/Delta F Max:")
        self.label3.setStyleSheet("font-size: 16px;")
        self.slider3 = SliderLineEditWidget(
            init=1.0, minimum=0, maximum=800, tooltip="Adjust delta (0 to 800)",
        )
        self.slider3.hide()

        self.label4 = QtWidgets.QLabel("Levels (ASK/PSK):")
        self.label4.setStyleSheet("font-size: 16px;")
        self.levels_combo = QtWidgets.QComboBox()
        self.levels_combo.addItems(["2", "4", "6", "8"])
        self.levels_combo.setToolTip("Select number of levels (2, 4, 6, 8)")
        self.levels_combo.setCurrentText("2")
        self.levels_combo.setStyleSheet("font-size: 16px;")
        self.levels_combo.hide()

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        layout.addWidget(self.combo)
        layout.addWidget(self.label1)
        layout.addWidget(self.slider1)
        layout.addWidget(self.label2)
        layout.addWidget(self.slider2)
        layout.addWidget(self.label3)
        layout.addWidget(self.slider3)
        layout.addWidget(self.label4)
        layout.addWidget(self.levels_combo)

    def update_visibility(self, mod_type):
        self.slider3.hide()
        self.levels_combo.hide()
        if mod_type in ["DSB-TC", "DSB-SC", "SSB (USB)", "SSB (LSB)"]:
            self.label1.setText("Modulation Index:")
            self.label3.setText("")
            self.label4.setText("")
            self.slider1.show()
            self.label2.setText("Amplitude:")
            self.slider2.show()
        elif mod_type in ["PM", "FM"]:
            self.label1.setText("Amplitude:")
            self.slider1.show()
            self.label2.setText("")
            self.slider2.hide()
            self.label3.setText("Delta Phi Max" if mod_type == "PM" else "Delta F Max")
            self.slider3.show()
        elif mod_type == "ASK":
            self.label1.setText("Amplitude:")
            self.slider1.show()
            self.label2.setText("")
            self.slider2.hide()
            self.label4.setText("Levels (ASK/PSK):")
            self.levels_combo.show()
        elif mod_type in ["PSK (BPSK)", "PSK (QPSK)"]:
            self.label1.setText("Amplitude:")
            self.slider1.show()
            self.label2.setText("")
            self.slider2.hide()
            self.label4.setText("")
            self.levels_combo.hide()
        elif mod_type == "FSK":
            self.label1.setText("Freq 1 Factor:")
            self.slider1.show()
            self.label2.setText("Freq 2 Factor:")
            self.slider2.show()
            self.label3.setText("")
            self.slider3.hide()
            self.label4.setText("")
            self.levels_combo.hide()


class NodeWidgetWrapper(NodeBaseWidget):
    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("modulation_node")
        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class ModulationNode(BaseNode):
    __identifier__ = "dsp"
    NODE_NAME = "Modulation Node"

    def __init__(self):
        super(ModulationNode, self).__init__()
        self.mod_type = "DSB-TC"
        self.modulation_index = 0.5
        self.modulation_amplitude = 1.0
        self.delta_phi_max = 1.0
        self.delta_f_max = 50.0
        self.freq_factor1 = 1.0
        self.freq_factor2 = 2.0
        self.levels = 2

        self.add_input("message")
        self.add_input("carrier")
        self.add_output("out")
        self.set_color(59, 12, 54)
        self.node_widget = NodeWidgetWrapper(self.view)
        self.add_custom_widget(self.node_widget, tab="Custom")

        def changeModType(value):
            custom_widget = self.node_widget.get_custom_widget()
            custom_widget.update_visibility(value)
            preset_values = {
                "DSB-TC": (0.5, 1.0),
                "DSB-SC": (0.5, 1.0),
                "PM": (1.0, 1.0),
                "FM": (50.0, 1.0),
                "SSB (USB)": (0.5, 1.0),
                "SSB (LSB)": (0.5, 1.0),
                "ASK": (1.0, 2),
                "FSK": (1.0, 2.0),  # freq factors
                "PSK (BPSK)": (1.0, 2),
                "PSK (QPSK)": (1.0, 4),
            }
            params = preset_values.get(value, (0.5, 1.0))
            if value in ["DSB-TC", "DSB-SC", "SSB (USB)", "SSB (LSB)"]:
                custom_widget.slider1.updateALL(params[0])
                self.modulation_index = params[0]
                custom_widget.slider2.updateALL(params[1])
                self.modulation_amplitude = params[1]
            elif value in ["PM", "FM"]:
                custom_widget.slider1.updateALL(params[1])
                self.modulation_amplitude = params[1]
                custom_widget.slider3.updateALL(params[0])
                self.delta_phi_max = min(100, params[0]) if value == "PM" else None
                self.delta_f_max = min(800, params[0]) if value == "FM" else None
            elif value == "FSK":
                custom_widget.slider1.updateALL(params[0])
                self.freq_factor1 = params[0]
                custom_widget.slider2.updateALL(params[1])
                self.freq_factor2 = params[1]
            elif value == "ASK":
                custom_widget.slider1.updateALL(params[0])
                self.modulation_amplitude = params[0]
                custom_widget.levels_combo.setCurrentText(str(params[1]))
                self.levels = params[1]
            elif value in ["PSK (BPSK)", "PSK (QPSK)"]:
                custom_widget.slider1.updateALL(params[0])
                self.modulation_amplitude = params[0]
                self.levels = 2 if value == "PSK (BPSK)" else 4
            self.mod_type = value

        def changeParam1(value):
            custom_widget = self.node_widget.get_custom_widget()
            mod_type = custom_widget.combo.currentText()
            if mod_type in ["DSB-TC", "DSB-SC", "SSB (USB)", "SSB (LSB)"]:
                self.modulation_index = min(5, value)
            elif mod_type in ["PM", "FM"]:
                self.modulation_amplitude = min(5, value)
            elif mod_type == "FSK":
                self.freq_factor1 = min(5, value)
            elif mod_type in ["ASK", "PSK (BPSK)", "PSK (QPSK)"]:
                self.modulation_amplitude = min(5, value)

        def changeParam2(value):
            custom_widget = self.node_widget.get_custom_widget()
            mod_type = custom_widget.combo.currentText()
            if mod_type in ["DSB-TC", "DSB-SC", "SSB (USB)", "SSB (LSB)"]:
                self.modulation_amplitude = min(5, value)
            elif mod_type == "FSK":
                self.freq_factor2 = min(5, value)

        def changeParam3(value):
            custom_widget = self.node_widget.get_custom_widget()
            mod_type = custom_widget.combo.currentText()
            if mod_type == "PM":
                self.delta_phi_max = min(100, value)
            elif mod_type == "FM":
                self.delta_f_max = min(800, value)

        def changeParam4(value):
            self.levels = int(value)

        custom_widget = self.node_widget.get_custom_widget()
        custom_widget.combo.currentTextChanged.connect(changeModType)
        custom_widget.slider1.valueChanged.connect(changeParam1)
        custom_widget.slider2.valueChanged.connect(changeParam2)
        custom_widget.slider3.valueChanged.connect(changeParam3)
        custom_widget.levels_combo.currentTextChanged.connect(changeParam4)

        changeModType(self.mod_type)

    def compute(self):
        message_port = self.get_input("message")
        carrier_port = self.get_input("carrier")
        if not message_port or not carrier_port:
            return np.zeros(gbl.chunksize)
        message_connections = message_port.connected_ports()
        carrier_connections = carrier_port.connected_ports()
        if not message_connections or not carrier_connections:
            return np.zeros(gbl.chunksize)
        message_node = message_connections[0].node()
        carrier_node = carrier_connections[0].node()
        message_signal = message_node.compute()
        carrier_signal = carrier_node.compute()
        time = np.arange(len(message_signal)) / gbl.samplerate

        # extract carrier freqeuncy
        carrier_fft = np.fft.fft(carrier_signal)
        freqs = np.fft.fftfreq(len(carrier_signal), d=1 / gbl.samplerate)
        positive_freqs = freqs[: len(freqs) // 2]
        magnitudes = np.abs(carrier_fft[: len(carrier_fft) // 2])
        carrier_freq_estimate = positive_freqs[np.argmax(magnitudes)]

        mod_type = self.mod_type

        if mod_type in ["DSB-TC", "DSB-SC"]:
            modulated = am_modulate(
                message_signal,
                carrier_signal,
                mod_type,
                self.modulation_index,
                self.modulation_amplitude,
            )
        elif mod_type == "PM":
            modulated, _ = angle_modulate(
                message_signal,
                time,
                "PM",
                delta_phi_max=self.delta_phi_max,
                carrier_signal=carrier_signal,
                carrier_amplitude=self.modulation_amplitude,
            )
        elif mod_type == "FM":
            modulated, _ = angle_modulate(
                message_signal,
                time,
                "FM",
                delta_f_max=self.delta_f_max,
                carrier_signal=carrier_signal,
                carrier_amplitude=self.modulation_amplitude,
            )
        elif mod_type in ["SSB (USB)", "SSB (LSB)"]:
            modulated, _ = ssb_modulate_with_arbitrary_carrier(
                message_signal,
                carrier_signal,
                time,
                gbl.samplerate,
                sideband="USB" if mod_type == "SSB (USB)" else "LSB",
            )
        elif mod_type == "ASK":
            modulated = ask_modulate(message_signal, carrier_signal, levels=self.levels)
        elif mod_type == "FSK":
            freq1 = self.freq_factor1 * carrier_freq_estimate
            freq2 = self.freq_factor2 * carrier_freq_estimate
            modulated = fsk_modulate(message_signal, freq1, freq2, time)
        elif mod_type in ["PSK (BPSK)", "PSK (QPSK)"]:
            levels = 2 if mod_type == "PSK (BPSK)" else 4
            modulated = psk_modulate(
                message_signal, carrier_freq_estimate, time, levels=levels
            )

        return modulated if "modulated" in locals() else np.zeros(gbl.chunksize)
