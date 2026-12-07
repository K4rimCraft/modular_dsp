from Qt import QtWidgets, QtCore
from NodeGraphQt import NodeGraph, BaseNode


from NodeGraphQt import NodeBaseWidget


class MyCustomWidget(QtWidgets.QWidget):
    """
    Custom widget to be embedded inside a node.
    """

    def __init__(self, parent=None):
        super(MyCustomWidget, self).__init__(parent)

        self.btn = QtWidgets.QPushButton("Compute")

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.btn)



class NodeWidgetWrapper(NodeBaseWidget):
    """
    Wrapper that allows the widget to be added in a node object.
    """

    def __init__(self, parent=None):
        super(NodeWidgetWrapper, self).__init__(parent)

        # set the name for node property.
        self.set_name("print_node")

        # set the label above the widget.
        # self.set_label("Add node")

        # set the custom widget.
        self.set_custom_widget(MyCustomWidget())
        # widget : QtWidgets.QPushButton= self.get_custom_widget().btn
        
        # widget.clicked.connect(self.on_value_changed)
        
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
        # widget = self.get_custom_widget()
        # s = widget.textbox.text()
        # return int(s) if s.isdecimal() else 0
        print('wew')

    def set_value(self, value):

        print('qwe?')
        # widget.textbox.setText(int(value))


class PrintNode(BaseNode):
    """
    Example node.
    """

    # set a unique node identifier.
    __identifier__ = "dsp"

    # set the initial default node name.
    NODE_NAME = "Print Node"

    def __init__(self):
        super(PrintNode, self).__init__()

        # create input and output port.
        self.add_input("in")

       
        # add custom widget to node with "node.view" as the parent.
        node_widget = NodeWidgetWrapper(self.view)
        node_widget.get_custom_widget().btn.clicked.connect(self.compute)
        self.add_custom_widget(node_widget, tab="Custom")
    
    def compute(self):
        print(self.get_input('in').connected_ports()[0].node().compute())
            
  
