import os
from pathlib import Path
import sys

_ROOT_DIR = Path(__file__).resolve().parent.parent
_SRC_DIR = _ROOT_DIR / "src"
for _p in (str(_ROOT_DIR), str(_SRC_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from Qt import QtWidgets, QtGui

import pyqtgraph as pg


import pywinstyles

from src.globalVar import ROOT_DIR
from GUI.module_bar_widget import ModuleBarWidget

from nodes.convolution_node import ConvolutionNode
from nodes.distortion_node import DistortionNode
from nodes.downsampling_node import DownsamplingNode
from nodes.echo_node import EchoNode
from nodes.modulation_node import ModulationNode
from nodes.noise_remover_node import NoiseNode
from nodes.reverb_node import ReverbNode
from nodes.soundfile_node import SoundFileNode
from nodes.soundinput_node import SoundInputNode
from src.GUI.custom_node_graph import CustomNodeGraph
from src.GUI.fft_plot_widget import FFTPlotWidget
from src.GUI.time_plot_widget import TimePlotWidget
from src.nodes.equalizer.equalizer_node import EqualizerNode
from src.nodes.add_node import AddNode
from src.nodes.oscliator_node import OscilatorNode
from src.nodes.soundoutput_node import SoundOutputNode

import qdarktheme


if __name__ == "__main__":

    pg.setConfigOptions(antialias=True)

    app = QtWidgets.QApplication(["-platform", "windows:darkmode=1"])

    # Load a custom TTF font
    font_id = QtGui.QFontDatabase.addApplicationFont(
        str(ROOT_DIR / "src" / "Assets" / "Lexend-Regular.ttf")
    )
    if font_id == -1:
        print("Failed to load font.")
        sys.exit(1)

    # Get the font family name (some fonts have multiple styles, take the first)
    font_family = QtGui.QFontDatabase.applicationFontFamilies(font_id)[0]

    # Set the font globally
    custom_font = QtGui.QFont(font_family, 10)  # Set point size as needed
    app.setFont(custom_font)

    qdarktheme.setup_theme()

    # create node graph controller.
    graph = CustomNodeGraph()

    # register node class.

    graph.register_node(AddNode)
    graph.register_node(OscilatorNode)
    graph.register_node(SoundOutputNode)
    graph.register_node(EqualizerNode)
    graph.register_node(SoundInputNode)
    graph.register_node(SoundFileNode)
    graph.register_node(ReverbNode)
    graph.register_node(ModulationNode)
    graph.register_node(DownsamplingNode)
    graph.register_node(ConvolutionNode)
    graph.register_node(DistortionNode)
    graph.register_node(EchoNode)
    graph.register_node(NoiseNode)

    graph_widget = graph.widget

    timeWidget = TimePlotWidget()
    fftWidget = FFTPlotWidget()
    moduleBar = ModuleBarWidget(graph)

    layout = QtWidgets.QGridLayout()
    layout.addWidget(moduleBar, 0, 0, 1, 2)
    layout.addWidget(graph_widget, 1, 0, 2, 2)
    layout.addWidget(timeWidget, 3, 0)
    layout.addWidget(fftWidget, 3, 1)

    layout.setRowStretch(1, 3)
    layout.setRowStretch(2, 4)
    layout.setRowStretch(3, 2)

    hotkey_path = Path(
        Path(__file__).parent.resolve(), "GUI", "context_menu", "hotkeys.json"
    )
    graph.set_context_menu_from_file(hotkey_path, "graph")

    HomeWidget = QtWidgets.QWidget()
    HomeWidget.setLayout(layout)
    pywinstyles.apply_style(HomeWidget, "dark")
    HomeWidget.show()

    soundoutnode = graph.create_node("dsp.SoundOutputNode")
    soundinnode = graph.create_node("dsp.SoundInputNode")
    # soundfilenode = graph.create_node("dsp.SoundFileNode")

    soundoutnode.worker.samples.connect(timeWidget.timeGraphUpdate)
    soundoutnode.worker.processingTime.connect(timeWidget.updateBufferLabel)
    soundoutnode.worker.samples.connect(fftWidget.fftGraphUpdate)

    app.exec_()
