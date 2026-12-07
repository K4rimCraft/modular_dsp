from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode

from NodeGraphQt import NodeBaseWidget
import numpy as np
from GUI.slider_lineedit_widget import SliderLineEditWidget
from src.DSP.reverb import Reverb
import src.globalVar as gbl


class MyCustomWidget(QtWidgets.QWidget):
    """
    Custom widget for ReverbNode with a combo box and two sliders in a vertical layout.
    """

    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)

        self.combo = QtWidgets.QComboBox()
        self.combo.addItems(["Custom", "Small Room", "Medium Hall", "Large Cathedral"])
        self.combo.setToolTip("Select a reverb preset or adjust manually")
        self.combo.setCurrentText("Small Room")
        self.combo.setStyleSheet("font-size: 16px;")

        self.label1 = QtWidgets.QLabel("Reverb Time (Seconds):")
        self.label1.setStyleSheet("font-size: 16px;")

        self.slider1 = SliderLineEditWidget(
            init=0.5,
            minimum=0,
            maximum=4,
            tooltip="Adjust reverb time (0.0 to 4.0 seconds)",
            resolution=100,
        )

        self.label2 = QtWidgets.QLabel("Mix (%):")
        self.label2.setStyleSheet("font-size: 16px;")

        self.slider2 = SliderLineEditWidget(
            init=0.3,
            minimum=0,
            maximum=1,
            tooltip="Adjust wet/dry mix (0.0 to 1.0)",
            resolution=100,
        )

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        layout.addWidget(self.label1)
        layout.addWidget(self.slider1)

        layout.addWidget(self.label2)
        layout.addWidget(self.slider2)

        layout.addWidget(self.combo)


class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("reverb_node")
        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class ReverbNode(BaseNode):
    """
    Node for applying reverb effect with preset selection and parameter sliders.
    """

    __identifier__ = "dsp"
    NODE_NAME = "Reverb Node"

    def __init__(self):
        super(ReverbNode, self).__init__()
        self.reverb = Reverb()
        self.mode = "Small Room"

        self.add_input("in")
        self.add_output("out")
        self.set_color(38, 1, 61)
        self.node_widget = NodeWidgetWrapper(self.view)
        self.add_custom_widget(self.node_widget, tab="Custom")

        def changeMode(value):
            preset_values = {
                "Small Room": (0.5, 0.3),
                "Medium Hall": (1.0, 0.5),
                "Large Cathedral": (2.0, 0.7),
            }
            T, mix = preset_values.get(value, (1.0, 0.5))
            self.reverb.set_T(T)
            self.reverb.set_mix(mix)
            custom_widget = self.node_widget.get_custom_widget()
            custom_widget.slider1.updateALL(T)
            custom_widget.slider2.updateALL(mix)

        def changeReverbTime(value):

            T = value
            self.reverb.set_T(T)

        def changeReverbMix(value):

            mix = value
            self.reverb.set_mix(mix)

        custom_widget = self.node_widget.get_custom_widget()
        custom_widget.combo.currentTextChanged.connect(changeMode)
        custom_widget.slider1.valueChanged.connect(changeReverbTime)
        custom_widget.slider2.valueChanged.connect(changeReverbMix)

        changeMode(self.mode)

    def compute(self):
        port = self.get_input("in")
        if not port:
            return np.zeros(gbl.chunksize)
        connections = port.connected_ports()
        if not connections:
            return np.zeros(gbl.chunksize)
        upstream_node = connections[0].node()
        output_signal = upstream_node.compute()
        output_signal = self.reverb.process(output_signal)
        return output_signal
