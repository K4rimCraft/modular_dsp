from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode

from NodeGraphQt import NodeBaseWidget
import numpy as np
from GUI.slider_lineedit_widget import SliderLineEditWidget
from src.DSP.downsampling import downsample_in_time, downsample_in_amplitude
import src.globalVar as gbl


class DownsamplingWidget(QtWidgets.QWidget):
    """
    Custom widget for DownsamplingNode with two sliders in a vertical layout.
    """

    def __init__(self, parent=None):
        super(DownsamplingWidget, self).__init__(parent)

        self.label1 = QtWidgets.QLabel("Downsampling Factor (D):")
        self.label1.setStyleSheet("font-size: 16px;")

        self.slider1 = SliderLineEditWidget(
            init=1,
            minimum=1,
            maximum=32,
            tooltip="Adjust time downsampling factor (1 to 32)",
            integer=True,
        )

        self.label2 = QtWidgets.QLabel("Amplitude Levels:")
        self.label2.setStyleSheet("font-size: 16px;")

        self.slider2 = SliderLineEditWidget(
            init=256,
            minimum=2,
            maximum=256,
            tooltip="Adjust amplitude quantization levels (2 to 256)",
            integer=True,
        )

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        layout.addWidget(self.label1)
        layout.addWidget(self.slider1)

        layout.addWidget(self.label2)
        layout.addWidget(self.slider2)


class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("downsampling_node")
        self.set_custom_widget(DownsamplingWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class DownsamplingNode(BaseNode):
    """
    Node for applying downsampling in time and amplitude with parameter sliders.
    """

    __identifier__ = "dsp"
    NODE_NAME = "Downsampling Node"

    def __init__(self):
        super(DownsamplingNode, self).__init__()

        # Default values
        self.downsample_factor = 1  # Default: No time downsampling
        self.amplitude_levels = 256  # Default: Full resolution

        self.add_input("in")
        self.add_output("out")
        self.set_color(8, 40, 46)  # Different color from the Reverb node
        self.node_widget = NodeWidgetWrapper(self.view)
        self.add_custom_widget(self.node_widget, tab="Custom")

        def changeDownsampleFactor(value):
            self.downsample_factor = int(value)

        def changeAmplitudeLevels(value):
            self.amplitude_levels = int(value)

        custom_widget = self.node_widget.get_custom_widget()
        custom_widget.slider1.valueChanged.connect(changeDownsampleFactor)
        custom_widget.slider2.valueChanged.connect(changeAmplitudeLevels)

    def compute(self):
        port = self.get_input("in")
        if not port:
            return np.zeros(gbl.chunksize)

        connections = port.connected_ports()
        if not connections:
            return np.zeros(gbl.chunksize)

        upstream_node = connections[0].node()
        input_signal = upstream_node.compute()

        # Apply downsampling in time
        time_downsampled = downsample_in_time(input_signal, self.downsample_factor)

        # Apply downsampling in amplitude
        output_signal = downsample_in_amplitude(time_downsampled, self.amplitude_levels)

        return output_signal
