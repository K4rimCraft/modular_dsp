from Qt import QtWidgets, QtCore, QtGui, QtSvg
from NodeGraphQt import NodeGraph, BaseNode


from NodeGraphQt import NodeBaseWidget
from GUI.slider_lineedit_widget import SliderLineEditWidget
from src.globalVar import ROOT_DIR
import src.DSP.oscillators as osc


class SvgButton(QtSvg.QSvgWidget):
    clicked = QtCore.Signal()

    def __init__(self, path):
        super(SvgButton, self).__init__(str(ROOT_DIR / path.lstrip("/")))
        self.setStyleSheet(
            "background-color: transparent; border-radius: 5px; border: 1px solid rgba(70,70,70,255); padding: 10px"
        )
        self.setFixedSize(70, 40)
        self._lastpos = None

    def mousePressEvent(self, event):
        self.clicked.emit()


class MyCustomWidget(QtWidgets.QWidget):
    """
    Custom widget to be embedded inside a node.
    """

    modeChanged = QtCore.Signal(str)

    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)
        self.init = "Sine"
        self.typeLabel = QtWidgets.QLabel("Type:")
        self.typeLabel.setStyleSheet("font-size: 16px;")
        self.frequencyLabel = QtWidgets.QLabel("Frequency (Hz):")
        self.frequencyLabel.setStyleSheet("font-size: 16px;")
        self.gainLabel = QtWidgets.QLabel("Gain (%):")
        self.gainLabel.setStyleSheet("font-size: 16px;")
        self.sineButton = SvgButton("/src/Assets/sine.svg")
        self.sineButton.setProperty("name", "Sine")
        self.sawButton = SvgButton("/src/Assets/saw.svg")
        self.sawButton.setProperty("name", "Saw")
        self.sqrButton = SvgButton("/src/Assets/square.svg")
        self.sqrButton.setProperty("name", "Square")
        self.triButton = SvgButton("/src/Assets/triangle.svg")
        self.triButton.setProperty("name", "Triangle")
        self.noiseButton = SvgButton("/src/Assets/whitenoise.svg")
        self.noiseButton.setProperty("name", "Noise")

        self.gainSlider = SliderLineEditWidget(
            minimum=0, maximum=2, init=1, resolution=100
        )

        self.frequncySlider = SliderLineEditWidget(minimum=0, maximum=20000, init=100)

        self.sineButton.setStyleSheet(
            "background-color: rgba(80,80,130,120);border-radius: 5px; border: 1px solid rgba(70,70,70,255)"
        )

        def noiseButtonClick():
            self.update(self.noiseButton)

        self.noiseButton.clicked.connect(noiseButtonClick)

        def triButtonClick():
            self.update(self.triButton)

        self.triButton.clicked.connect(triButtonClick)

        def sineButtonClick():
            self.update(self.sineButton)

        self.sineButton.clicked.connect(sineButtonClick)

        def sawButtonClick():
            self.update(self.sawButton)

        self.sawButton.clicked.connect(sawButtonClick)

        def sqrButtonClick():
            self.update(self.sqrButton)

        self.sqrButton.clicked.connect(sqrButtonClick)

        self.combo = QtWidgets.QComboBox()
        self.combo.addItems(["Sine", "Saw", "Square", "Triangle", "Noise"])

        layout = QtWidgets.QGridLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.typeLabel, 0, 0, 1, 5)
        layout.addWidget(self.sineButton, 1, 0)
        layout.addWidget(self.sawButton, 1, 1)
        layout.addWidget(self.sqrButton, 1, 2)
        layout.addWidget(self.triButton, 1, 3)
        layout.addWidget(self.noiseButton, 1, 4)
        layout.addWidget(self.frequencyLabel, 2, 0, 1, 5)
        layout.addWidget(self.frequncySlider, 3, 0, 1, 5)

        layout.addWidget(self.gainLabel, 4, 0, 1, 5)
        layout.addWidget(self.gainSlider, 5, 0, 1, 5)

    def update(self, button):
        self.init = button.property("name")
        self.modeChanged.emit(button.property("name"))
        self.sineButton.setStyleSheet(
            "background-color: transparent;border-radius: 5px; border: 1px solid rgba(70,70,70,255)"
        )
        self.sawButton.setStyleSheet(
            "background-color: transparent;border-radius: 5px; border: 1px solid rgba(70,70,70,255)"
        )
        self.sqrButton.setStyleSheet(
            "background-color: transparent;border-radius: 5px; border: 1px solid rgba(70,70,70,255)"
        )
        self.triButton.setStyleSheet(
            "background-color: transparent;border-radius: 5px; border: 1px solid rgba(70,70,70,255)"
        )
        self.noiseButton.setStyleSheet(
            "background-color: transparent;border-radius: 5px; border: 1px solid rgba(70,70,70,255)"
        )
        button.setStyleSheet(
            "background-color: rgba(80,80,130,120);border-radius: 5px; border: 1px solid rgba(70,70,70,255)"
        )


class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)
        self.set_name("osc_widget")

        self.set_custom_widget(MyCustomWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class OscilatorNode(BaseNode):
    """
    Example node.
    """

    # set a unique node identifier.
    __identifier__ = "dsp"

    # set the initial default node name.
    NODE_NAME = "Oscilator Node"

    def __init__(self):
        super(OscilatorNode, self).__init__()
        self.gain = 1
        self.frequency = 100
        self.mode = "Sine"
        self.pastGain = 1
        self.phase = 0.0  # phase in range [0.0, 1.0)
        # create input and output port.

        self.add_output("out")
        self.node_widget = NodeWidgetWrapper(self.view)
        self.set_color(2, 45, 77)

        def changeMode(value):
            self.mode = value

        def changeFreq(value):
            self.frequency = value

        def changeGain(value):
            self.gain = value

        self.widget: MyCustomWidget = self.node_widget.get_custom_widget()
        self.widget.modeChanged.connect(changeMode)
        self.widget.frequncySlider.valueChanged.connect(changeFreq)
        self.widget.gainSlider.valueChanged.connect(changeGain)

        self.add_custom_widget(self.node_widget, tab="Custom")

    def compute(self):

        signal, self.phase, self.pastGain = osc.generate_waveform(
            wave_type=self.mode,
            gain=self.gain,
            freq=self.frequency,
            phase=self.phase,
            pastgain=self.pastGain,
        )
        return signal


def getIcon(path: str, color):

    pixmap = QtGui.QPixmap(str(ROOT_DIR / path.lstrip("/")))
    pixmap.scaled(QtCore.QSize(500, 500))
    painter = QtGui.QPainter(pixmap)
    painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceIn)
    painter.setBrush(color)
    painter.setPen(color)
    painter.drawRect(pixmap.rect())
    painter.end()
    return QtGui.QIcon(pixmap)
