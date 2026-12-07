from pathlib import Path
import sys
from Qt import QtWidgets, QtGui, QtSvg, QtCore

from src.globalVar import ROOT_DIR



class ModuleBarWidget(QtWidgets.QWidget):
    def __init__(self, graph):
        super().__init__()

        scroll_area = QtWidgets.QScrollArea()
        scroll_area.setWidgetResizable(True)

        container = QtWidgets.QWidget()
        container.setContentsMargins(0, 0, 0, 5)

        # +++++++++++++++++++++++++++++++
        oscButton = self.createButton(
            name="Oscillator",
            nodeName="dsp.OscilatorNode",
            color="379cfa",
            iconcolor=QtGui.QColor.fromRgb(55, 156, 250, 200),
            iconpath="/src/Assets/osc.svg",
            graph=graph,
        )

        # +++++++++++++++++++++++++++++++
        eqButton = self.createButton(
            name="Equalizer",
            nodeName="dsp.EqualizerNode",
            color="ff9940",
            iconcolor=QtGui.QColor.fromRgb(255, 153, 64, 200),
            iconpath="/src/Assets/equalizer.svg",
            graph=graph,
        )
        # +++++++++++++++++++++++++++++++
        fileButton = self.createButton(
            name="File",
            nodeName="dsp.SoundFileNode",
            color="e8e8e8",
            iconcolor=QtGui.QColor.fromRgb(232, 232, 232, 200),
            iconpath="/src/Assets/audiofile.svg",
            graph=graph,
        )
        # +++++++++++++++++++++++++++++++
        sigmaButton = self.createButton(
            name="Add",
            nodeName="dsp.AddNode",
            color="fa7390",
            iconcolor=QtGui.QColor.fromRgb(250, 115, 144, 200),
            iconpath="/src/Assets/sigma.svg",
            graph=graph,
        )
        # +++++++++++++++++++++++++++++++
        reverbButton = self.createButton(
            name="Reverb",
            nodeName="dsp.ReverbNode",
            color="c26eff",
            iconcolor=QtGui.QColor.fromRgb(194, 110, 255, 200),
            iconpath="/src/Assets/reverb.svg",
            graph=graph,
        )

        # +++++++++++++++++++++++++++++++
        downsampleButton = self.createButton(
            name=" Downsampling",
            nodeName="dsp.DownsamplingNode",
            color="78ffef",
            iconcolor=QtGui.QColor.fromRgb(120, 255, 239, 200),
            iconpath="/src/Assets/sampling.svg",
            graph=graph,
        )

        # +++++++++++++++++++++++++++++++
        modButton = self.createButton(
            name="Modulation",
            nodeName="dsp.ModulationNode",
            color="fa70c3",
            iconcolor=QtGui.QColor.fromRgb(250, 112, 195, 200),
            iconpath="/src/Assets/mod.svg",
            graph=graph,
        )

        # +++++++++++++++++++++++++++++++

        distButton = self.createButton(
            name="Distortion",
            nodeName="dsp.DistortionNode",
            color="ff5252",
            iconcolor=QtGui.QColor.fromRgb(255, 82, 82, 200),
            iconpath="/src/Assets/dist.svg",
            graph=graph,
        )

        # +++++++++++++++++++++++++++++++
        noiseButton = self.createButton(
            name="Noise Reduction",
            nodeName="dsp.NoiseNode",
            color="fff64f",
            iconcolor=QtGui.QColor.fromRgb(255, 246, 79, 200),
            iconpath="/src/Assets/noise.svg",
            graph=graph,
        )

        convButton = self.createButton(
            name="Convolution",
            nodeName="dsp.ConvolutionNode",
            color="5eff4d",
            iconcolor=QtGui.QColor.fromRgb(94, 255, 77, 200),
            iconpath="/src/Assets/convolve.svg",
            graph=graph,
        )
        echoButton = self.createButton(
            name="Echo",
            nodeName="dsp.EchoNode",
            color="50f2a9",
            iconcolor=QtGui.QColor.fromRgb(80, 242, 169, 200),
            iconpath="/src/Assets/echo.svg",
            graph=graph,
        )

        layout = QtWidgets.QHBoxLayout(container)
        layout.addWidget(oscButton)
        layout.addWidget(fileButton)
        layout.addWidget(sigmaButton)
        layout.addWidget(eqButton)
        layout.addWidget(reverbButton)
        layout.addWidget(downsampleButton)
        layout.addWidget(modButton)
        layout.addWidget(distButton)
        layout.addWidget(noiseButton)
        layout.addWidget(convButton)
        layout.addWidget(echoButton)
        scroll_area.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        # scroll_area.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        scroll_area.setFrameShape(QtWidgets.QFrame.NoFrame)
        scroll_area.setWidget(container)
        h_scrollbar = scroll_area.horizontalScrollBar()
        h_scrollbar.setOrientation(QtCore.Qt.Horizontal)

        vbox = QtWidgets.QVBoxLayout(self)
        vbox.setContentsMargins(10, 0, 10, 0)
        vbox.setSpacing(0)
        vbox.addWidget(h_scrollbar)
        vbox.addWidget(scroll_area)

        h_scrollbar.valueChanged.connect(scroll_area.horizontalScrollBar().setValue)
        scroll_area.horizontalScrollBar().valueChanged.connect(h_scrollbar.setValue)
        self.scroll_area = scroll_area
        self.h_scrollbar = h_scrollbar

    def resizeEvent(self, event):
        super().resizeEvent(event)

       
        content_width = self.scroll_area.widget().sizeHint().width()
        available_width = self.scroll_area.width()

        # If the content exceeds the available width, show the scrollbar
        if content_width > available_width:
            self.h_scrollbar.setVisible(True)
        else:
            self.h_scrollbar.setVisible(False)

    def createButton(self, name, nodeName, graph, iconcolor, color, iconpath):

        def buttonClicked():
            graph.create_node(nodeName)

        button = QtWidgets.QPushButton(name)
        button.setIcon(getIcon(iconpath, iconcolor))
        button.setIconSize(QtCore.QSize(50, 50))
        button.setStyleSheet(
            """
        QPushButton {
            color: #CC%s;
            font-size: 22px;
            
        
        }
        QPushButton:hover {
            background-color: #20%s; 
        
        }
        """
            % (color, color)
        )
        button.clicked.connect(buttonClicked)
        return button


def getIcon(path: str, color):

    pixmap = QtGui.QPixmap(str(ROOT_DIR / path.lstrip("/")))
    painter = QtGui.QPainter(pixmap)
    painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceIn)
    painter.setBrush(color)
    painter.setPen(color)
    painter.drawRect(pixmap.rect())
    painter.end()
    return QtGui.QIcon(pixmap)
