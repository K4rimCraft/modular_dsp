import queue
from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode

import numpy as np
from NodeGraphQt import NodeBaseWidget

from src.soundprocesser import InputSoundWorker, OutputSoundWorker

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
        self.set_name("soundinput_node")
        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class SoundInputNode(BaseNode):

    __identifier__ = "dsp"

    NODE_NAME = "SoundInput Node"

    def __init__(self):
        super(SoundInputNode, self).__init__()

        self.add_output("out")
        self.is_protected = True

        self.worker = InputSoundWorker()
        self.buffer = self.worker.buffer

    def compute(self):

        try:
            return self.buffer.get_nowait().flatten()
        except queue.Empty:
            return np.zeros((gbl.chuncksize, 1), dtype=np.float32)
