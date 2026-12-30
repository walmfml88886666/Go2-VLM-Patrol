"""First-person observations at the planning boundary of a synthetic yard."""
from math import cos, sin
from pathlib import Path
from .routes import STEP
from .review import Review
from .focus import shortlist


def scene(world, p, yaw):
    """Camera right is local -Y at zero heading. Image up has positive Z."""
    x,y = (v*STEP for v in p)
    pitch = .17
    right = f'{sin(yaw)} {-cos(yaw)} 0'
    up = f'{cos(yaw)*sin(pitch)} {sin(yaw)*sin(pitch)} {cos(pitch)}'
    parts = [f"""<mujoco>
      <visual><global offwidth="640" offheight="384"/>
        <headlight ambient=".42 .42 .42" diffuse=".5 .5 .5"/></visual>
      <asset>
        <texture name="floor" type="2d" builtin="checker" rgb1=".60 .68 .72"
          rgb2=".72 .78 .81" width="256" height="256"/>
        <material name="tile" texture="floor" texrepeat="2 2" texuniform="true"/>
        <texture type="skybox" builtin="gradient" rgb1=".47 .65 .77"
          rgb2=".89 .92 .95" width="128" height="768"/>
      </asset><worldbody>
      <light pos="6 4 6" dir="0 0 -1"/>
      <geom type="plane" size="0 0 .1" material="tile"/>
      <camera name="front" pos="{x} {y} .46" xyaxes="{right} {up}" fovy="65"/>
    """]
    w,h = world.width*STEP, world.height*STEP
    for a,b,c,d in ((0,h/2,.04,h/2),(w,h/2,.04,h/2),(w/2,0,w/2,.04),(w/2,h,w/2,.04)):
        parts.append(f'<geom type="box" pos="{a-.2} {b-.2} .85" size="{c} {d} .85" rgba=".42 .55 .63 1"/>')
    for a,b in sorted(world.obstacles):
        color = '.78 .39 .13' if 7<=b<=12 else '.12 .35 .41'
        parts.append(f'<geom type="box" pos="{a*STEP} {b*STEP} .36" size=".2 .2 .36" rgba="{color} 1"/>')
    return ''.join(parts)+'</worldbody></mujoco>'


def capture(world,p,yaw):
    import mujoco as mj
    from PIL import Image
    model = mj.MjModel.from_xml_string(scene(world,p,yaw))
    data = mj.MjData(model)
    mj.mj_forward(model,data)
    with mj.Renderer(model,height=384,width=640) as renderer:
        renderer.update_scene(data,camera='front')
        return Image.fromarray(renderer.render().copy())


class CameraReview(Review):
    def __init__(self, model, output, limited=False):
        super().__init__(model,output)
        self.limited = limited
        self.images.mkdir(parents=True,exist_ok=False)

    def at_pose(self,world,p,yaw,rows):
        if self.model is not None and len(shortlist(rows)) == 1:
            return self.skip(rows)
        try:
            image = capture(world,p,yaw)
            image.save(self.images/f'{self.seq+1:03d}.jpg',quality=94)
        except (ImportError,OSError,ValueError,RuntimeError):
            self.seq += 1
            self.records.append(dict(status='camera_unavailable',selected=0,rows=rows))
            return 0,'camera_unavailable'
        if self.model is None:
            self.seq += 1
            self.records.append(dict(status='captured',selected=0,rows=rows))
            return 0,'captured'
        return self(rows)
