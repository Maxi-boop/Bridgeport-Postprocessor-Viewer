#max :)
import os
import matplotlib.pyplot as plt
import numpy as np
import math
import matplotlib.cm as cm

from mpl_toolkits.mplot3d import axes3d


class BridgeportExplorer:
    def __init__(self, inputfile, outputfile=None, x_min=None, x_max=None, show_text_label=False, text_spacing=0):
        self.inputfile = inputfile
        self.outputfile = outputfile
        self.currentCoordinate = Vector(0, 0, 0)
        self.x_min = x_min
        self.x_max = x_max
        self.show_text_label = show_text_label
        self.text_spacing = text_spacing

        self.axisPoints = []
        self.axis_colors = []

    def readLine(self):
        def on_click(event):
            global ix, iy
            ix, iy = event.xdata, event.ydata

            print(f"({ix},{iy})")

        try:
            with open(self.inputfile, "r") as file:
                for line in file:
                    content = line.split()
                    match content[1]:
                        case "LINE":
                            self.makeLine(content)
                            pass
                        case "RAPID":
                            self.makeRapid(content)
                            pass
                        case "ARC|CNTRPT":
                            self.makeArc(content)
                            pass
                        case _:
                            print(content[0], end="")
                            print(content[1])

            # CREATE MATPLOTLIB PLOT
            fig = plt.figure(figsize=plt.figaspect(2.0))
            fig.suptitle("Visual of Milling Machine cutting")

            # CREATE SCATTOGRAM
            ax1 = fig.add_subplot(2, 2, 1, projection="3d")

            x = np.array([])
            y = np.array([])
            z = np.array([])
            colors = np.array(self.axis_colors)

            for vector in self.axisPoints:
                x = np.append(x, vector.getX())
                y = np.append(y, vector.getY())
                z = np.append(z, vector.getZ())

            # X,Y,Z = np.meshgrid(x, y, z)
            ax1.scatter(x, y, z, zdir="z", c=colors, marker="o")
            # ax.plot_surface(X, Y, Z, cmap="cool", alpha=0.3)
            ax1.set_title(f"Plot of {self.inputfile}")
            ax1.set_aspect('equal', adjustable='box')
            ax1.set_xlabel('X')
            ax1.set_ylabel('Y')
            ax1.set_zlabel('Z')

            # show smaller graph
            ax2 = fig.add_subplot(2, 2, 2, projection="3d")
            ax2.set_xlabel('X')
            ax2.set_ylabel('Y')
            ax2.set_zlabel('Z')
            ax2.set_aspect('equalxy', adjustable='box')
            try:
                sliced_x = x[max(1,self.x_min) : min(len(x), self.x_max)]
                sliced_y = y[max(1,self.x_min) : min(len(y), self.x_max)]
                sliced_z = z[max(1,self.x_min) : min(len(z), self.x_max)]
                colors = self.axis_colors[max(1,self.x_min) : min(len(self.axis_colors), self.x_max)]
                print(self.x_min, self.x_max)
                index = self.x_min

                color_map_type = 'plasma'
                color_map_text_type = 'hsv'
                cmap = plt.colormaps.get_cmap(color_map_type)
                cmap_text = plt.colormaps.get_cmap(color_map_text_type)
                cmap_colors = []
                for x, y, z in zip(sliced_x, sliced_y, sliced_z):
                    if self.show_text_label and  self.text_spacing != 0:
                        if index % self.text_spacing == 0:
                            ax2.text(
                                x,
                                y,
                                z,
                                index,
                                "x",
                                color=cmap_text(1. * 1. *(index - self.x_min) / (len(sliced_x))),
                                alpha=0.8,
                            )
                    
                    #add a CMAP color
                    cmap_colors.append(1. * 1. *(index - self.x_min) / (len(sliced_x)))
                    index += 1
                # X,Y,Z = np.meshgrid(x, y, z)
                cmap_colors = np.array(cmap_colors)
                ax2.scatter(
                    sliced_x,
                    sliced_y,
                    sliced_z,
                    zdir="z",
                    c=cmap_colors,
                    cmap=color_map_type,
                    marker="o",
                )
                # ax.plot_surface(X, Y, Z, cmap="cool", alpha=0.3)
                ax2.set_title(
                    f"Plot of {self.inputfile}, Sliced [{max(1,self.x_min)}, {min(len(self.axis_colors), self.x_max)})"
                )
            except Exception as e:
                print(f"Whoops an error has occured! \n {e}")

            ax2.sharex(ax1)
            ax2.sharey(ax1)
            ax2.sharez(ax1)

            # CREATE AVERAGE DIFFERENCE
            ax3 = fig.add_subplot(2, 2, (3, 4))
            total_displacement = []
            total_displacement_2D = []

            # removes all the rapid from the array. Makes them empty spaces going to -1
            total_displacement_not_rapid = []
            for i in range(len(self.axisPoints) - 1):
                total_displacement.append(
                    self.axisPoints[i].vectorDistance(self.axisPoints[i + 1])
                )
                total_displacement_2D.append(
                    self.axisPoints[i].vectorDistance2D(self.axisPoints[i + 1])
                )

                if not (self.axis_colors[i] == "red"):
                    total_displacement_not_rapid.append(
                        self.axisPoints[i].vectorDistance2D(self.axisPoints[i + 1])
                    )
                else:
                    total_displacement_not_rapid.append(np.nan)

            difference_x = np.linspace(
                start=1, stop=len(self.axisPoints) - 1, num=len(self.axisPoints) - 1
            )
            difference_td = np.array(total_displacement)
            difference_td_2D = np.array(total_displacement_2D)
            difference_td_2D_nr = np.array(total_displacement_not_rapid)

            ax3.plot(difference_x, difference_td, c="r", label="VECTOR DISTANCE, 3D")
            ax3.plot(
                difference_x,
                difference_td_2D,
                c="b",
                alpha=0.35,
                label="VECTOR DISTANCE, 2D",
            )
            ax3.plot(
                difference_x,
                difference_td_2D_nr,
                c="g",
                label="VECTOR DISTANCE 2D, EXCLUDING RAPID",
                linestyle="dashed",
            )
            ax3.grid(True)
            ax3.legend()
            ax3.set_xlabel("Counter (N-CODE, indexed)")
            ax3.set_ylabel("Distanced Traveled (IN)")

            cid = fig.canvas.mpl_connect("button_press_event", on_click)
            plt.show()
        except Exception as e:
            print(f"Whoops there was an error {e}")

    def makeLine(self, input):
        coordinates = Vector(
            x=float(input[3][1:]), y=float(input[4][1:]), z=float(input[5][1:])
        )
        feed = int(input[6][1])

        self.appendToArray(coordinate=coordinates, color="blue")

    def makeArc(self, input):
        # 0485 ARC|CNTRPT ABS CCW X0.5619 Y1.3252 Z-0.097 XC0.5777 YC1.3445 F5.

        clockWise = input[3] == "CW"
        coordinates = Vector(
            x=float(input[4][1:]), y=float(input[5][1:]), z=float(input[6][1:])
        )
        center_coordinates = Vector(x=float(input[7][2:]), y=float(input[8][2:]))
        feed = int(input[9][1])

        self.appendToArray(coordinate=coordinates, color="green")

    def makeRapid(self, input):
        # 0715 RAPID ABS X2.4802 Y1.2281 Z0.2
        coordinates = Vector(
            x=float(input[3][1:]), y=float(input[4][1:]), z=float(input[5][1:])
        )

        self.appendToArray(coordinate=coordinates, color="red")

    def appendToArray(self, coordinate, color):
        self.axisPoints.append(coordinate)
        self.axis_colors.append(color)


class Vector:
    def __init__(self, x, y, z=None):
        self.x = x
        self.y = y
        self.z = z

    def getX(self):
        return self.x

    def getY(self):
        return self.y

    def getZ(self):
        return self.z

    def vectorDistance(self, otherVector):
        xy = math.sqrt(
            (self.getX() - otherVector.getX()) ** 2
            + (self.getY() - otherVector.getY()) ** 2
        )
        yz = math.sqrt(
            (self.getZ() - otherVector.getZ()) ** 2
            + (self.getY() - otherVector.getY()) ** 2
        )
        return math.sqrt(xy**2 + yz**2)

    def vectorDistance2D(self, otherVector):
        return math.sqrt(
            (self.getX() - otherVector.getX()) ** 2
            + (self.getY() - otherVector.getY()) ** 2
        )

    def __str__(self):
        return f"{(self.x,self.y,self.z)}"


user_input = input("Type in X_MIN X_MAX: ").split()
show_text = input("Type in SHOW_TEXT_LABEl (True/False) SPACING").split()

# directory = os.fsencode("..\WCP-BEARING-BLOCK")
# for file in os.listdir(directory):
#     filename = os.fsdecode(file)
#     path = os.path.join(directory, file)
#     startup = BridgeportExplorer(
#         inputfile=path,
#         x_min=int(user_input[0]),
#         x_max=int(user_input[1]),
#     )
#     startup.readLine()
filename = "..\WCP-BEARING-BLOCK\Ba892.pgm"
startup = BridgeportExplorer(
    inputfile=filename,
    x_min=int(user_input[0]),
    x_max=int(user_input[1]),
    show_text_label = bool(show_text[0]),
    text_spacing = int(show_text[1])
)
startup.readLine()
