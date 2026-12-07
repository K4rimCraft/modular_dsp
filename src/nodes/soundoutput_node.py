from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode

import numpy as np
from NodeGraphQt import NodeBaseWidget

from src.soundprocesser import OutputSoundWorker

import src.DSP.oscillators as osc
import src.globalVar as gbl


class MyCustomWidget(QtWidgets.QWidget):

    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)

        self.btn = QtWidgets.QPushButton("Compute")

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.btn)


class NodeWidgetWrapper(NodeBaseWidget):

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("soundoutput_node")
        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class SoundOutputNode(BaseNode):

    __identifier__ = "dsp"

    NODE_NAME = "SoundOutput Node"

    def __init__(self):
        super(SoundOutputNode, self).__init__()

        self.add_input("in")
        self.is_protected = True

        self.worker = OutputSoundWorker(self)

    def compute(self):
        port = self.get_input("in")

        if not port:
            return np.zeros(gbl.chunksize)

        connections = port.connected_ports()
        if not connections:
            return np.zeros(gbl.chunksize)

        upstream_node = connections[0].node()
        return upstream_node.compute()
