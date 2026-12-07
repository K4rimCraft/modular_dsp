from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode


from NodeGraphQt import NodeBaseWidget


class MyCustomWidget(QtWidgets.QWidget):
    """
    Custom widget to be embedded inside a node.
    """

    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)
        self.textbox = QtWidgets.QLineEdit()
        self.textbox.setText('1')
        # self.btn_go = QtWidgets.QPushButton("Go")

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.textbox)

        # layout.addWidget(self.btn_go)


class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)

        # set the name for node property.
        self.set_name("scalar_node")

        # set the label above the widget.
        # self.set_label("Add node")

        # set the custom widget.
        self.set_custom_widget(MyCustomWidget())
        widget : QtWidgets.QLineEdit= self.get_custom_widget().textbox
        
        # widget.textChanged.connect(self.on_value_changed)
        
        # connect up the signals & slots.
        # self.wire_signals()

    # def wire_signals(self):
    #     widget = self.get_custom_widget()

    #     # wire up the combo boxes.
    #     widget.combo_1.currentIndexChanged.connect(self.on_value_changed)
    #     widget.combo_2.currentIndexChanged.connect(self.on_value_changed)

    #     # wire up the button.
    #     widget.btn_go.clicked.connect(self.on_btn_go_clicked)

    # def on_btn_go_clicked(self):
    #     print('Clicked on node: "{}"'.format(self.node.name()))

    def get_value(self):
        return 0

    def set_value(self, value):

        print('set?')
        # widget.textbox.setText(int(value))


class ScalarNode(BaseNode):
    """
    Example node.
    """

    # set a unique node identifier.
    __identifier__ = "dsp"

    # set the initial default node name.
    NODE_NAME = "Scalar Node"

    def __init__(self):
        super(ScalarNode, self).__init__()

        # create input and output port.
        self.add_input("in")
        self.add_output("out")
        def ffff( value,wewe):
            print(wewe + 1)
        # add custom widget to node with "node.view" as the parent.
        self.node_widget = NodeWidgetWrapper(self.view)
        self.node_widget.value_changed.connect(ffff)
        self.add_custom_widget( self.node_widget, tab="Custom")
        
    def compute(self):
        
        s = self.node_widget.get_custom_widget().textbox.text()
        return int(s) if s.isdecimal() else 0  
        
