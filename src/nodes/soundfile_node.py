import queue
from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode

import numpy as np
from NodeGraphQt import NodeBaseWidget
import pywinstyles

from src.soundprocesser import InputSoundWorker, OutputSoundWorker

import src.DSP.oscillators as osc
import src.globalVar as gbl
import soundfile as sf


def getOpenFilesAndDirs(
    parent=None, caption="", directory="", filter="", initialFilter="", options=None
):
    def updateText():
        # update the contents of the line edit widget with the selected files
        selected = []
        for index in view.selectionModel().selectedRows():
            selected.append('"{}"'.format(index.data()))
        lineEdit.setText(" ".join(selected))

    dialog = QtWidgets.QFileDialog(parent, windowTitle=caption)
    dialog.setFileMode(dialog.ExistingFile)
    pywinstyles.apply_style(dialog, "dark")
    if options:
        dialog.setOptions(options)
    dialog.setOption(dialog.DontUseNativeDialog, True)
    if directory:
        dialog.setDirectory(directory)
    if filter:
        dialog.setNameFilter(filter)
        if initialFilter:
            dialog.selectNameFilter(initialFilter)


    dialog.accept = lambda: QtWidgets.QDialog.accept(dialog)


    stackedWidget = dialog.findChild(QtWidgets.QStackedWidget)
    view = stackedWidget.findChild(QtWidgets.QListView)
    view.selectionModel().selectionChanged.connect(updateText)

    lineEdit = dialog.findChild(QtWidgets.QLineEdit)
    # clear the line edit contents whenever the current directory changes
    dialog.directoryEntered.connect(lambda: lineEdit.setText(""))

    dialog.exec_()
    return dialog.selectedFiles()


class MyCustomWidget(QtWidgets.QWidget):
    status = QtCore.Signal(str)

    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)
        self.soundFilePath = None
        self.btnPlay = QtWidgets.QPushButton("Play")
        self.btnPause = QtWidgets.QPushButton("Pause")
        self.btnLoad = QtWidgets.QPushButton("Load")
        self.soundFileName = QtWidgets.QLabel("File: None")
        self.timeElapsed = QtWidgets.QLabel("Time: None")
        self.setStyleSheet("font-size: 16px;")
        def loadClick():
            self.soundFilePath = getOpenFilesAndDirs(filter="Audio Files (*.wav *.mp3 *.flac)")[0]
            self.soundFileName.setText("File: " + self.soundFilePath.split('/')[-1])
            print(self.soundFilePath)
            self.status.emit(self.soundFilePath)

        def playClick():
            self.status.emit("Play")

        def pauseClick():
            self.status.emit("Pause")

        self.btnLoad.clicked.connect(loadClick)
        self.btnPlay.clicked.connect(playClick)
        self.btnPause.clicked.connect(pauseClick)

   

        layout = QtWidgets.QGridLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.btnPlay,0,0)
        layout.addWidget(self.btnPause,0,1)
        layout.addWidget(self.btnLoad,0,2)
        layout.addWidget(self.soundFileName,1,0,1,3)
        layout.addWidget(self.timeElapsed,2,0,1,3)


class NodeWidgetWrapper(NodeBaseWidget):

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("soundfile_node")
        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class SoundFileNode(BaseNode, QtCore.QObject):

    __identifier__ = "dsp"

    NODE_NAME = "SoundFile Node"
    timeUpdated = QtCore.Signal(str)

    def __init__(self):
        super(SoundFileNode, self).__init__()
        self.soundFile = None
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self._update_time)
        self.timer.start(100)
        self.set_color(66, 66, 66)
        self.add_output("out")
        self.status = None
     
        node_widget = NodeWidgetWrapper(self.view)
        self.add_custom_widget(node_widget, tab="Custom")

        def statusUpdate(value):

            if value == "Play":
                self.status = value
            elif value == "Pause":
                self.status = value
            else:
                self.soundFile = sf.SoundFile(value, "r")

        self.widget: MyCustomWidget = node_widget.get_custom_widget()
        self.widget.status.connect(statusUpdate)
   

    def _update_time(self):
        if self.soundFile is None:
            return
        current_time = self.soundFile.tell() / self.soundFile.samplerate
        time_str = f"{int(current_time//60):02d}:{current_time%60:04.1f}"
        self.widget.timeElapsed.setText("Time: " +time_str)

    def compute(self):
        if self.status == "Play":
            data = self.soundFile.read(gbl.chunksize, dtype="float32", always_2d=True)

            if len(data) < gbl.chunksize:
                self.soundFile.seek(0)
                pad = np.zeros(gbl.chunksize - len(data), dtype=np.float32)
                data = np.vstack((data, pad))
            data = np.mean(data, axis=1)

            return data
        else:
            return np.zeros(gbl.chunksize, dtype=np.float32)
            print(data.shape)
