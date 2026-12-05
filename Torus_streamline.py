import numpy as np
import magpylib as magpy
from scipy.spatial.transform import Rotation as ROT
import pyvista as pv

R=7
camera_zoom = 17

coil = magpy.Collection()
probes = np.empty((0, 3)) 
probes_n = np.empty((0, 3)) 


normal_def=np.array([0, 0, 1])
thetas = np.linspace(0,2*np.pi,18, endpoint=False)
for th in thetas:
    pos = np.array([[R*np.cos(th),R*np.sin(th),0]])
    probes = np.append(probes,pos, axis=0)
    normal = np.array([[-R* np.sin(th),R*np.cos(th),0]])
    probes_n = np.append(probes_n,normal, axis=0)

    rotation, _ = ROT.align_vectors(normal.reshape(1, -1), normal_def.reshape(1, -1))
    winding = magpy.current.Circle(
         current=2000,
         diameter=10,
         position=pos,
         orientation=rotation
     )
    coil.add(winding)



coil.add(magpy.current.Circle(
         current=3000,
         diameter=14,))
if True:
    coil.add(magpy.current.Circle(
            position=(0,0,5),
            current=-200,
            diameter=30*0.7,))

    coil.add(magpy.current.Circle(
            position=(0,0,-5),
            current=-200,
            diameter=30*0.7,))

if False:
    helper_current = 00
    coil.add(magpy.current.Circle(
            position=(0,0,-2.5),
            current=-helper_current,
            diameter=31,)) 

    coil.add(magpy.current.Circle(
            position=(0,0,2.5),
            current=helper_current,
            diameter=31,)) 
if False:

    coil.add(magpy.current.Circle(
            position=(0,0,2),
            current=-200,
            diameter=32,))

    coil.add(magpy.current.Circle(
            position=(0,0,-2),
            current=-200,
            diameter=32,))

    # streamlines

N=60
L=30

Grid= pv.ImageData(
    dimensions= (N+1, N+1, N+1),
        spacing = (L/N, L/N, L/N),
        origin=(-L/2, -L/2, -L/2)
)

if False:
    #print(probes)
    #print(probes.shape)

    for i, probe in enumerate(probes):
        b_probe= coil.getB(probe)
        print(probe[0]**2+probe[1]**2+probe[2]**2)

Grid["B"]= coil.getB(Grid.points)

circle_seed = pv.Circle( radius=2.1, resolution=12)



seed = pv.Disc(center=(0,7,0),inner=1.5, 
outer= 3.5, r_res=0, c_res=64, normal=(1,0,0))
seed = circle_seed.translate((0,7,0)).rotate_y(90, inplace=True)

seed = pv.Line((0,4.5,0),(0,9.5,0),resolution=1)
#seed = pv.Line((0,9,0),(0,11,0),resolution=1)
seed = pv.PointSet(np.array([(0,11,0)]))

Feldlinien = Grid.streamlines_from_source(
    seed,
    vectors="B",
    max_step_length= 0.1,
    max_length= 10000,
    max_steps=80000,
    integration_direction="forward"
)

Clipped_Feldlinien = Feldlinien.clip(normal="x", origin=(0,0,0), invert=True)


pl = pv.Plotter()

pl = magpy.show(coil, canvas=pl, backend= "pyvista", units_length= "m", return_fig=True)

pl.add_mesh(pv.Sphere(radius=0.1, center=(0,10,0)))

pl.add_mesh(Feldlinien.tube(radius=0.04), cmap="bwr")

#pl.add_mesh(Clipped_Feldlinien.tube(radius=0.04), cmap="bwr")


pl.add_axes(
    xlabel="X [m]",
    ylabel="Y [m]",
    zlabel="Z [m]",
    line_width=4,
    label_size=(0.15, 0.15)
)
pl.camera.position = (camera_zoom*2,camera_zoom*2,camera_zoom*1)
pl.camera.focal_point=(0,0,0)
pl.show()