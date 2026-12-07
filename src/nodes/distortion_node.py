from Qt import QtWidgets
from NodeGraphQt import NodeGraph, BaseNode

from NodeGraphQt import NodeBaseWidget
import numpy as np
from DSP.distortion import foldback, fuzz, hard_clipping, soft_clipping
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
        self.combo.addItems(["Hard", "Soft", "Fuzz", "Fold"])
        self.combo.setToolTip("Select distortion mode")
        self.combo.setCurrentText("Hard")
        self.combo.setStyleSheet("font-size: 16px;")

        self.label1 = QtWidgets.QLabel("Gain (%):")
        self.label1.setStyleSheet("font-size: 16px;")

        def changeWhatsShown(value):
            if value in ["Soft", "Fuzz"]:
                self.slider1.show()
                self.label1.show()
                self.slider2.hide()
                self.label2.hide()
            elif value == "Fold":
                self.slider1.hide()
                self.label1.hide()
                self.slider2.show()
                self.label2.show()
            else:
                self.slider1.show()
                self.label1.show()
                self.slider2.show()
                self.label2.show()

        self.combo.currentTextChanged.connect(changeWhatsShown)

        self.slider1 = SliderLineEditWidget(
            init=1,
            minimum=0,
            maximum=5,
            tooltip="Adjust gain",
            resolution=100,
        )

        self.label2 = QtWidgets.QLabel("Threshhold:")
        self.label2.setStyleSheet("font-size: 16px;")

        self.slider2 = SliderLineEditWidget(
            init=1,
            minimum=0,
            maximum=1,
            tooltip="Adjust threshhold",
            resolution=100,
        )

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self.combo)
        layout.addWidget(self.label1)
        layout.addWidget(self.slider1)

        layout.addWidget(self.label2)
        layout.addWidget(self.slider2)
        layout.addStretch()


class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("distortion_node")
        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class DistortionNode(BaseNode):

    __identifier__ = "dsp"
    NODE_NAME = "Distortion Node"

    def __init__(self):
        super(DistortionNode, self).__init__()

        self.mode = "Hard"
        self.threshhold = 1
        self.gain = 1

        self.add_input("in")
        self.add_output("out")
        self.set_color(41, 9, 9)
        self.node_widget = NodeWidgetWrapper(self.view)
        self.add_custom_widget(self.node_widget, tab="Custom")

        def changeMode(value):
            self.mode = value

        def changeGain(value):
            self.gain = value

        def changeThreshhold(value):
            self.threshhold = value

        custom_widget = self.node_widget.get_custom_widget()
        custom_widget.combo.currentTextChanged.connect(changeMode)
        custom_widget.slider1.valueChanged.connect(changeGain)
        custom_widget.slider2.valueChanged.connect(changeThreshhold)

    def compute(self):
        port = self.get_input("in")
        if not port:
            return np.zeros(gbl.chunksize)
        connections = port.connected_ports()
        if not connections:
            return np.zeros(gbl.chunksize)
        upstream_node = connections[0].node()
        output_signal = upstream_node.compute()

        if self.mode == "Hard":
            output_signal = hard_clipping(
                output_signal, gbl.chunksize, self.gain, self.threshhold
            )
        elif self.mode == "Soft":
            output_signal = soft_clipping(output_signal, gbl.chunksize, self.gain)
        elif self.mode == "Fuzz":
            output_signal = fuzz(output_signal, gbl.chunksize, self.gain)
        else:
            output_signal = foldback(output_signal, self.threshhold)

        return output_signal
