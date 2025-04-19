import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QPointF
import pyqtgraph as pg
import numpy as np

class DraggableScatterPlot(pg.PlotWidget):

    def __init__(self, parent=None, num_points=1):
        super().__init__(parent)
        self.scatter_item = pg.ScatterPlotItem(size=20, pen=pg.mkPen('w'), brush=pg.mkBrush('b'))
        self.addItem(self.scatter_item)
        self.points_data = []
        self.selected_point_index = None
        self.drag_start_pos = None
        self._initialize_points(num_points)
        

    def _initialize_points(self, num_points):
        x = np.random.rand(num_points) * 10
        y = np.random.rand(num_points) * 10
        self.points_data = [{'pos': (xi, yi), 'data': i} for i, (xi, yi) in enumerate(zip(x, y))]
        self.scatter_item.setData(self.points_data)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = self.plotItem.vb.mapSceneToView(event.scenePosition())
            clicked_points = self.scatter_item.pointsAt(pos)
            if clicked_points.size > 0:
                clicked_spot_pos = clicked_points[0].pos()
                all_spots = self.scatter_item.points()
                for i, spot in enumerate(all_spots):
                    if spot.pos() == clicked_spot_pos:
                        self.selected_point_index = i
                        self.drag_start_pos = pos
                        self.plotItem.vb.setMouseEnabled(x=False, y=False)  # Disable pan/zoom
                        event.accept()
                        break
                else:
                    self.selected_point_index = None
                    self.drag_start_pos = None
            else:
                self.selected_point_index = None
                self.drag_start_pos = None
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.selected_point_index is not None:
            if self.drag_start_pos:
                current_pos = self.plotItem.vb.mapSceneToView(event.scenePosition())
                delta = current_pos - self.drag_start_pos
                new_x = self.points_data[self.selected_point_index]['pos'][0] + delta.x()
                new_y = self.points_data[self.selected_point_index]['pos'][1] + delta.y()
                self.points_data[self.selected_point_index]['pos'] = (new_x, new_y)
                self.scatter_item.setData(self.points_data)
                self.drag_start_pos = current_pos
                event.accept()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.selected_point_index is not None:
            print(f"Point {self.selected_point_index} moved to: {self.points_data[self.selected_point_index]['pos']}")
            self.selected_point_index = None
            self.drag_start_pos = None
            self.plotItem.vb.setMouseEnabled(x=True, y=True)  # Re-enable pan/zoom
            event.accept()
        super().mouseReleaseEvent(event)

    def get_point_coordinates(self):
        coordinates = []
        for i, data in enumerate(self.points_data):
            coordinates.append({'index': i, 'x': data['pos'][0], 'y': data['pos'][1]})
        return coordinates

if __name__ == '__main__':
    app = QApplication(sys.argv)
    plot_widget = DraggableScatterPlot(num_points=2)
    plot_widget.setWindowTitle("Draggable Scatter Plot")
    plot_widget.show()
    app.exec()