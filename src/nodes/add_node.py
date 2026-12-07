
from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode
from src.globalVar import chunksize, samplerate

from NodeGraphQt import NodeBaseWidget
import numpy as np


class MyCustomWidget(QtWidgets.QWidget):
    """
    Custom widget to be embedded inside a node.
    """

    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)
        self.label = QtWidgets.QLabel()
        self.label.setText("ADD")
        self.label.setStyleSheet("color: yellow;")
        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)


class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)

        self.set_name("add_node")
        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class AddNode(BaseNode):
    """
    Example node.
    """

    # set a unique node identifier.
    __identifier__ = "dsp"

    # set the initial default node name.
    NODE_NAME = "Add Node"

    def __init__(self):
        super(AddNode, self).__init__()

        # create input and output port.
        self.add_input("in1")
        self.add_input("in2")
        self.add_output("out")
        self.set_color(54, 20, 38)

        node_widget = NodeWidgetWrapper(self.view)

        self.add_custom_widget(node_widget, tab="Custom")

    def compute(
        self,
    ):
        def get_signal(input_name):
            port = self.get_input(input_name)
            if port:
                connections = port.connected_ports()
                if connections:
                    return connections[0].node().compute()
            return np.zeros(chunksize)

        signal1 = get_signal("in1")
        signal2 = get_signal("in2")

        return signal1 + signal2
