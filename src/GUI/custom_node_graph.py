from NodeGraphQt import NodeGraph


class CustomNodeGraph(NodeGraph):

    def delete_nodes(self, nodes, push_undo=True):
        # Filter out protected nodes
        nodes_to_delete = [
            node for node in nodes if not getattr(node, "is_protected", False)
        ]
        if nodes_to_delete:
            super().delete_nodes(nodes_to_delete, push_undo=push_undo)

    def delete_node(self, node, push_undo=True):
        # Filter out protected nodes
        node_to_delete = node if not getattr(node, "is_protected", False) else None
        if node_to_delete:
            super().delete_node(node_to_delete, push_undo=push_undo)
