from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode

from NodeGraphQt import NodeBaseWidget
import numpy as np
from src.GUI.slider_lineedit_widget import SliderLineEditWidget
from src.DSP.noise_remover import NoiseRemover
import src.globalVar as gbl


class MyCustomWidget(QtWidgets.QWidget):
    """
    Custom widget for NoiseRemoverNode with two sliders in a vertical layout.
    """

    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)

        self.label = QtWidgets.QLabel("Threshold (%):")
        self.label.setStyleSheet("font-size: 16px;")

        self.slider = SliderLineEditWidget(
            init=0.3,
            minimum=0,
            maximum=1,
            resolution= 100
        )

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        layout.addWidget(self.label)
        layout.addWidget(self.slider)


class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("noise_remover")
        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class NoiseNode(BaseNode):
    """
    Node for applying noise remover with preset selection and parameter sliders.
    """

    __identifier__ = "dsp"
    NODE_NAME = "Noise Node"

    def __init__(self):
        super(NoiseNode, self).__init__()
        self.noiseRemover = NoiseRemover()

        self.add_input("in")
        self.add_output("out")
        self.set_color(49, 47, 15)
        self.node_widget = NodeWidgetWrapper(self.view)
        self.add_custom_widget(self.node_widget, tab="Custom")

        def changeNoiseLevel(value):
            self.noiseRemover.set_NL(value)

        def changeThreshold(value):
            Th = value
            self.noiseRemover.set_Th(Th)

        custom_widget = self.node_widget.get_custom_widget()
        custom_widget.slider.valueChanged.connect(changeThreshold)


    def compute(self):
        port = self.get_input("in")
        if not port:
            return np.zeros(gbl.chunksize)
        connections = port.connected_ports()
        if not connections:
            return np.zeros(gbl.chunksize)
        upstream_node = connections[0].node()
        output_signal = upstream_node.compute()
        output_signal = self.noiseRemover.process(output_signal)
        return output_signal