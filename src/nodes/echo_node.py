from Qt import QtWidgets
from NodeGraphQt import NodeGraph, BaseNode

from NodeGraphQt import NodeBaseWidget
import numpy as np
from DSP.distortion import foldback, fuzz, hard_clipping, soft_clipping
from GUI.slider_lineedit_widget import SliderLineEditWidget
from src.DSP.echo import Echo
import src.globalVar as gbl


class MyCustomWidget(QtWidgets.QWidget):
    """
    Custom widget for ReverbNode with a combo box and two sliders in a vertical layout.
    """

    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)

        self.label1 = QtWidgets.QLabel("Decay time (Seconds):")
        self.label1.setStyleSheet("font-size: 16px;")

        self.sliderDecay = SliderLineEditWidget(
            init=0.1,
            minimum=0.01,
            maximum=1,
            tooltip="Adjust decay time",
            resolution=100,
        )

        self.label2 = QtWidgets.QLabel("Feedback:")
        self.label2.setStyleSheet("font-size: 16px;")

        self.sliderFeedback = SliderLineEditWidget(
            init=0.3,
            minimum=0,
            maximum=1,
            tooltip="Adjust feedback",
            resolution=100,
        )

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self.label1)
        layout.addWidget(self.sliderDecay)

        layout.addWidget(self.label2)
        layout.addWidget(self.sliderFeedback)
        layout.addStretch()


class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("echo_node")
        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class EchoNode(BaseNode):

    __identifier__ = "dsp"
    NODE_NAME = "Echo Node"

    def __init__(self):
        super(EchoNode, self).__init__()
        self.decayTime = 0.1
        self.feedback = 0.3
        self.echo = Echo(self.decayTime, self.feedback)
        self.add_input("in")
        self.add_output("out")
        self.set_color(7, 59, 43)
        self.node_widget = NodeWidgetWrapper(self.view)
        self.add_custom_widget(self.node_widget, tab="Custom")

        def changeDecayTime(value):
            self.decayTime = value
            self.echo.set_parameters(self.decayTime, self.feedback)

        def changeFeedBack(value):
            self.feedback = value
            self.echo.set_parameters(self.decayTime, self.feedback)

        custom_widget = self.node_widget.get_custom_widget()
        custom_widget.sliderDecay.valueChanged.connect(changeDecayTime)
        custom_widget.sliderFeedback.valueChanged.connect(changeFeedBack)

    def compute(self):
        port = self.get_input("in")
        if not port:
            return np.zeros(gbl.chunksize)
        connections = port.connected_ports()
        if not connections:
            return np.zeros(gbl.chunksize)
        upstream_node = connections[0].node()
        output_signal = upstream_node.compute()

        output_signal = self.echo.process(output_signal)

        return output_signal
