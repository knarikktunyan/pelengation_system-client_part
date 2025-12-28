import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
import numpy as np


def calculate_phases(x_coords, y_coords, z_coords, azimuth_angles, elevation_angles, frequency):
    phase_matrix = np.zeros((len(elevation_angles), len(azimuth_angles), len(z_coords)), dtype='complex128')
    phase = np.zeros((len(z_coords)))

    distance_to_source = 1000  # Distance to the source in meters
    wavelength = 3e8 / frequency  # Wavelength in meters

    for az in azimuth_angles:
        for el in elevation_angles:
            x_source = np.sin(np.radians(az)) * np.cos(np.radians(el)) * distance_to_source
            y_source = np.cos(np.radians(az)) * np.cos(np.radians(el)) * distance_to_source
            z_source = np.sin(np.radians(el)) * distance_to_source

            distances = np.zeros((len(z_coords)))
            for i in range(len(z_coords)):
                distances[i] = np.sqrt((x_coords[i] - x_source) ** 2 + (y_coords[i] - y_source) ** 2 + (z_coords[i] - z_source) ** 2)
                phase[i] = (2 * np.pi * distances[i] / wavelength) % 360

            az_index = azimuth_angles.index(az)
            el_index = elevation_angles.index(el)
            phase_matrix[el_index, az_index, :] = np.exp(1j * np.radians(phase[:]))

    return phase_matrix


class SimpleGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Spectrum View and Dirfinder")

        main_layout = QVBoxLayout()

        # Connect and Empty Button, ID and Port Input Fields
        top_layout = QHBoxLayout()
        btn_conn = QPushButton("Connect")
        btn_conn.clicked.connect(self.start_action)
        btn_placeholder = QPushButton("")
        lbl_id = QLabel("ID:")
        self.inp_id = QLineEdit()
        lbl_port = QLabel("Port:")
        self.inp_port = QLineEdit()
        top_layout.addWidget(btn_conn)
        top_layout.addWidget(btn_placeholder)
        top_layout.addWidget(lbl_id)
        top_layout.addWidget(self.inp_id)
        top_layout.addWidget(lbl_port)
        top_layout.addWidget(self.inp_port)
        main_layout.addLayout(top_layout)

        # Spectrum Input Fields
        spectrum_layout = QHBoxLayout()
        lbl_freq = QLabel("Frequency (Hz):")
        self.inp_freq = QLineEdit()
        lbl_bw = QLabel("Bandwidth (Hz):")
        self.inp_bw = QLineEdit()
        lbl_grid = QLabel("Grid (Hz):")
        self.inp_grid = QLineEdit()
        spectrum_layout.addWidget(lbl_freq)
        spectrum_layout.addWidget(self.inp_freq)
        spectrum_layout.addWidget(lbl_bw)
        spectrum_layout.addWidget(self.inp_bw)
        spectrum_layout.addWidget(lbl_grid)
        spectrum_layout.addWidget(self.inp_grid)
        main_layout.addLayout(spectrum_layout)

        btn_start_spectrum = QPushButton("Start Spectrum")
        btn_start_spectrum.clicked.connect(self.plot_spectrum)
        main_layout.addWidget(btn_start_spectrum)

        # Spectrum Plot
        self.spectrum_canvas = FigureCanvas(plt.figure())
        main_layout.addWidget(self.spectrum_canvas)

        # Dirfinder Input Fields
        dirfinder_layout = QHBoxLayout()
        lbl_df_freq = QLabel("Frequency (Hz):")
        self.inp_df_freq = QLineEdit()
        lbl_df_bw = QLabel("Bandwidth (Hz):")
        self.inp_df_bw = QLineEdit()
        dirfinder_layout.addWidget(lbl_df_freq)
        dirfinder_layout.addWidget(self.inp_df_freq)
        dirfinder_layout.addWidget(lbl_df_bw)
        dirfinder_layout.addWidget(self.inp_df_bw)
        main_layout.addLayout(dirfinder_layout)

        btn_start_df = QPushButton("Start Dirfinder")
        btn_start_df.clicked.connect(self.start_dirfinder)
        main_layout.addWidget(btn_start_df)

        # Dirfinder Plot
        self.dirfinder_canvas = FigureCanvas(plt.figure())
        main_layout.addWidget(self.dirfinder_canvas)

        self.setLayout(main_layout)

    def start_action(self):
        QMessageBox.information(self, "Info", "Connect button pressed!")

    def plot_spectrum(self):
        try:
            freq = float(self.inp_freq.text())
            bw = float(self.inp_bw.text())
            grid = float(self.inp_grid.text())

            freqs = np.arange(freq - bw / 2, freq + bw / 2, grid)
            intensity = np.sin(freqs)  # Placeholder for actual intensity calculation

            self.spectrum_canvas.figure.clear()
            ax = self.spectrum_canvas.figure.add_subplot(111)
            ax.plot(freqs, intensity)
            ax.set_xlabel("Frequency (Hz)")
            ax.set_ylabel("Intensity")
            ax.set_title("Spectrum View")
            self.spectrum_canvas.draw()
        except ValueError:
            QMessageBox.critical(self, "Error", "Invalid input values for Frequency, Bandwidth, or Grid!")

    def start_dirfinder(self):
        try:
            frequency = float(self.inp_df_freq.text())
            bandwidth = float(self.inp_df_bw.text())

            # Antenna coordinates in meters
            x_coords = [0 * 1e-3, 20 * 1e-3, 40 * 1e-3, 60 * 1e-3]
            y_coords = [0 * 1e-3, 20 * 1e-3, 0 * 1e-3, 0 * 1e-3]
            z_coords = [0 * 1e-3, 0 * 1e-3, 20 * 1e-3, 0 * 1e-3]

            azimuth_angles = range(-120, 121, 1)
            elevation_angles = range(-50, 51, 1)
            phase_matrix = calculate_phases(x_coords, y_coords, z_coords, azimuth_angles, elevation_angles, frequency)
            
            self.plot_dirfinder(phase_matrix, azimuth_angles, elevation_angles)

        except ValueError:
            QMessageBox.critical(self, "Error", "Invalid input. Please enter numeric values.")

    def plot_dirfinder(self, phase_matrix, azimuth_angles, elevation_angles):
        self.dirfinder_canvas.figure.clear()
        fig = self.dirfinder_canvas.figure
        ax = fig.add_subplot(111)

        x, y = np.meshgrid(np.linspace(azimuth_angles[0], azimuth_angles[-1], phase_matrix.shape[1]),
                           np.linspace(elevation_angles[0], elevation_angles[-1], phase_matrix.shape[0]))

        result = np.abs(np.mean(phase_matrix, axis=2))

        cmap = ax.pcolormesh(x, y, result, cmap='jet')
        fig.colorbar(cmap, ax=ax, orientation='vertical')
        ax.set_xlabel('Azimuth (degrees)')
        ax.set_ylabel('Elevation (degrees)')
        ax.set_title('Dirfinder View')

        self.dirfinder_canvas.draw()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    gui = SimpleGUI()
    gui.show()
    sys.exit(app.exec_())
