from PySide2 import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode

from NodeGraphQt import NodeBaseWidget
import numpy as np
from GUI.slider_lineedit_widget import SliderLineEditWidget
from src.DSP.convolution import convolution
import src.globalVar as gbl


class ConvolutionWidget(QtWidgets.QWidget):
    """
    Custom widget for ConvolutionNode with controls for impulse response type.
    """

    def __init__(self, parent=None):
        super(ConvolutionWidget, self).__init__(parent)

        self.combo = QtWidgets.QComboBox()
        self.combo.addItems(["Custom", "Echo", "Low-pass", "High-pass"])
        self.combo.setToolTip("Select a convolution impulse response type")
        self.combo.setCurrentText("Echo")
        self.combo.setStyleSheet("font-size: 16px;")

        self.label1 = QtWidgets.QLabel("Impulse Response Strength:")
        self.label1.setStyleSheet("font-size: 16px;")

        self.slider1 = SliderLineEditWidget(
            init=0.5,
            minimum=0,
            maximum=1,
            tooltip="Adjust strength of the impulse response (0.0 to 1.0)",
            resolution=100,
        )

        self.label2 = QtWidgets.QLabel("Mix (%):")
        self.label2.setStyleSheet("font-size: 16px;")

        self.slider2 = SliderLineEditWidget(
            init=0.5,
            minimum=0,
            maximum=1,
            tooltip="Adjust wet/dry mix (0.0 to 1.0)",
            resolution=100,
        )

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        layout.addWidget(self.combo)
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
        self.set_name("convolution_node")
        self.set_custom_widget(ConvolutionWidget())

    def get_value(self):
        return

    def set_value(self, value):
        return


class ConvolutionNode(BaseNode):
    """
    Node for applying convolution effect with preset impulse responses and parameter sliders.
    """

    __identifier__ = "dsp"
    NODE_NAME = "Convolution Node"

    def __init__(self):
        super(ConvolutionNode, self).__init__()

        self.impulse_type = "Echo"
        self.strength = 0.5
        self.mix = 0.5
        self.impulse_response = None
        
        # Add two inputs - one for the main signal and one for optional external IR
        self.add_input("in")
        self.add_input("impulse (optional)")
        self.add_output("out")
        
        self.set_color(15, 51, 22) 
        self.node_widget = NodeWidgetWrapper(self.view)
        self.add_custom_widget(self.node_widget, tab="Custom")

        def changeImpulseType(value):
            self.impulse_type = value
            self._generate_impulse_response()

        def changeStrength(value):
            self.strength = value / 100.0
            self._generate_impulse_response()

        def changeMix(value):
            self.mix = value / 100.0

        custom_widget = self.node_widget.get_custom_widget()
        custom_widget.combo.currentTextChanged.connect(changeImpulseType)
        custom_widget.slider1.valueChanged.connect(changeStrength)
        custom_widget.slider2.valueChanged.connect(changeMix)

        # Initialize the impulse response
        self._generate_impulse_response()

    def _generate_impulse_response(self):
        """
        Generate an impulse response based on the selected type and strength.
        """
        chunksize = gbl.chunksize
        ir = np.zeros(chunksize)
        
        if self.impulse_type == "Custom":
            # Custom will use the secondary input if available
            pass
        
        elif self.impulse_type == "Echo":
            # Simple echo - a delta followed by another peak at a later time
            ir[0] = 1.0
            delay = int(chunksize * 0.3)  # 30% delay
            ir[delay] = self.strength
            
        elif self.impulse_type == "Low-pass":
            # Low-pass filter approximation
            for i in range(min(int(chunksize * 0.1), 50)):
                ir[i] = self.strength * np.exp(-i / (10.0 * self.strength))
                
        elif self.impulse_type == "High-pass":
            # High-pass filter approximation
            ir[0] = 1.0
            if chunksize > 1:
                ir[1] = -self.strength
        
        # Normalize the impulse response
        if np.max(np.abs(ir)) > 0:
            ir = ir / np.max(np.abs(ir))
            
        self.impulse_response = ir

    def compute(self):
        # Get the input signal
        input_port = self.get_input("in")
        if not input_port:
            return np.zeros(gbl.chunksize)
        
        input_connections = input_port.connected_ports()
        if not input_connections:
            return np.zeros(gbl.chunksize)
        
        upstream_node = input_connections[0].node()
        input_signal = upstream_node.compute()
        
        # Check if we have a custom impulse response connected
        ir_port = self.get_input("impulse (optional)")
        if ir_port and self.impulse_type == "Custom":
            ir_connections = ir_port.connected_ports()
            if ir_connections:
                ir_node = ir_connections[0].node()
                custom_ir = ir_node.compute()
                # Use the custom impulse response if it's valid
                if len(custom_ir) == gbl.chunksize:
                    ir = custom_ir
                else:
                    ir = self.impulse_response
            else:
                ir = self.impulse_response
        else:
            ir = self.impulse_response
        
        # Apply convolution
        wet_signal = convolution(input_signal, ir, gbl.chunksize)
        
        # Mix the dry and wet signals
        output_signal = (1.0 - self.mix) * input_signal + self.mix * wet_signal
        
        return wet_signal