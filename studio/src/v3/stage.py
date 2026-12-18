from base import *
import moderngl as gl, time
from PIL import Image, ImageFilter
from math import sin, cos, pi

cfg = spec("episode")
shots = spec("shots")
states = read(O / "positions.json")
camera = spec("manifest")["camera"]


def norm(a):
    return a / np.linalg.norm(a)


def basis(eye, target):
    z = norm(np.array(eye) - target)
    x = norm(np.cross([0, 0, 1], z))
    y = np.cross(z, x)
    return np.stack([x, y, z])


def smooth(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def point(square):
    return (ord(square[0]) - 97, int(square[1]) - 8, 0)


def scene(i):
    j = max(k for k, s in enumerate(shots) if s[0] <= i)
    start, kind, key, _ = shots[j]
    stop = shots[j + 1][0] if j + 1 < len(shots) else cfg["frames"]
    t = (i - start) / (stop - start - 1)
    v = smooth(t)
    objs = [("table", (0, 0, 0)), ("clock", (2, 1.72, -0.31))]
    danger = 0
    focus = None
    if kind in ("macro", "suspend", "reverse", "loop"):
        u = {"macro": v, "suspend": 1, "reverse": 1 - v, "loop": 0.28 * (1 - v)}[kind]
        danger = (
            smooth(t * 4) if kind == "suspend" else (1 - v if kind == "reverse" else 0)
        )
        z = 1.36 - 0.35 * u
        objs[1] = ("clock", (4.25, 2.34, -0.31))
        objs += [("P", (2, -1, 0)), ("crown", (2, -1, z))]
        aim = (2, -1, 1.02 - 0.13 * u)
        eye = (2.46 - 0.38 * u, -7.65 + 0.56 * u, 1.93 + 0.19 * u)
        mm = 100
    else:
        for sq, p in states[key]["pieces"].items():
            x, y, z = point(sq)
            if kind == "track" and p == "R":
                x -= 1.20 * t * t
            objs.append((p, (x, y, z)))
        if kind == "pawn":
            eye = (0.75 + 0.61 * v, -3.05 + 0.38 * v, 0.6 + 0.49 * v)
            aim = (2, -1 + 0.35 * v, 0.52)
            mm = 44
            focus = aim
        if kind == "king":
            eye = (-1.35 + 0.81 * v, -4.99, 0.96 + 0.91 * v)
            aim = (0, -1, 1.03)
            mm = 63
            focus = (0.35, -1.66 + 0.66 * v, 1)
        if kind == "rise":
            eye = (0.7 + 0.36 * v, -4.89 + 3.4 * v, 2.58 + 3.84 * v)
            aim = (1, -1, 0.65)
            mm = 32
        if kind == "queen":
            eye = (0.23 + 0.55 * v, -4.96, 2.35 - 1.08 * v)
            aim = (2, 0, 0.9)
            mm = 66
        if kind == "hero":
            eye = (0.95 + 0.34 * v, -2.98, 0.6 + 0.77 * v)
            aim = (2, 0, 0.67)
            mm = 53
        if kind == "track":
            eye = (1.20 - 0.63 * t, -2.71, 1.09 + 0.74 * v)
            aim = (2 - 1.2 * t * t, 0, 0.65)
            mm = 42
    return objs, np.array(eye), np.array(aim), mm, danger, np.array(focus or aim)


vert = """#version 330
in vec3 xyz;in vec3 normal;in float mat;
uniform vec3 shift,eye;uniform mat3 axes;uniform float lens;
out vec3 p,n;flat out int m;
void main(){
 p=xyz+shift;n=normal;m=int(mat+.5);
 vec3 s=axes*(p-eye);
 gl_Position=vec4(s.x*lens/10.125,s.y*lens/18.,-1.01*s.z-.201,-s.z);
}"""
frag = """#version 330
in vec3 p,n;flat in int m;
out vec4 color;
uniform vec3 eye;uniform float danger;uniform vec3 centers[3];
float sat(float x){return clamp(x,0.,1.);}
float gauss(float x,float y){return exp(-x*x-y*y);}
void main(){
 vec3 N=normalize(n);vec3 V=normalize(eye-p);if(dot(N,V)<0)N=-N;
 vec3 R=reflect(-V,N);
 float fres=pow(1.-sat(dot(V,N)),3.);
 float grain=sin(p.y*83.+sin(p.x*2.+p.y)*3.+sin(p.z*21.))+sin(p.y*257.+p.x*4.);
 vec3 base=vec3(.029,.021,.021);
 if(m==1)base=vec3(.89,.71,.48);
 if(m==2)base=vec3(.75,.4,.103);
 if(m==4)base=vec3(.087,.037,.021);
 if(m==5)base=vec3(.36,.186,.083);
 if(m==6)base=vec3(.46,.008,.014);
 if(m==7)base=vec3(.009,.022,.02);
 if(m==4||m==5)base*=1.+grain*.068;
 float ao=1.;
 if(m==4||m==5){
 for(int i=0;i<3;i++){
 vec2 d=p.xy-centers[i].xy;
 ao*=1.-.87*exp(-dot(d,d)*9.);
 d.x-=clamp(.32*(d.x+d.y),0.,.56);
 ao*=1.-.64*gauss((d.x-d.y*.6)*3.3,d.y*1.53)*smoothstep(-.2,.1,d.y);
 }}
 float light=sat(dot(N,normalize(vec3(-.83,-.65,1.1))));
 float edge=sat(dot(N,normalize(vec3(.8,.58,.42))));
 vec3 c=base*(.127+light*1.05+edge*vec3(1.,.47,.25));
 float a=atan(R.x,R.y);
 float key=gauss((a+2.17)*2.55,(R.z-.41)*1.24);
 float side=gauss((a-1.82)*4.,R.z*1.16);
 float top=gauss(R.x*2.8,R.y*2.8)*step(0.,R.z);
 vec3 env=vec3(1,.74,.48)*(key*1.23+top*.51)+vec3(1.,.31,.081)*gauss((a+.51)*3.,R.z*1.37)*1.47
  +mix(vec3(1.,.28,.085),vec3(2.4,.015,.025),danger)*(side+fres*.58);
 if(m==2){
 float band=smoothstep(.4,.6,cos(6.*a+R.z*2.));
 c=base*(.155+light*.24)+env*vec3(1.47,1.02,.48)+vec3(1.,.64,.22)*band*.42;
 }else c+=env*(m>=4&&m<6?.065:(m==0?.44:.22));
 c+=vec3(1.,.018,.024)*(danger*(edge*.48+fres*.7+max(N.x,0.)*.39));
 float dist=length(p-eye);
 c*=.83*ao*(1.-.89*smoothstep(5.25,8.6,dist));
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
 color=vec4(pow(clamp(c,0.,1.),vec3(.4545)),clamp(dist/14.,0.,1.));
}"""


class Stage:
    def __init__(self, width):
        self.w = width
        self.h = round(width * 16 / 9)
        c = self.c = gl.create_standalone_context(backend="egl")
        self.target = c.simple_framebuffer((self.w, self.h), components=4)
        self.target.use()
        c.enable(gl.DEPTH_TEST)
        self.g = c.program(vertex_shader=vert, fragment_shader=frag)
        self.geo = {
            k: c.vertex_array(
                self.g, [(c.buffer(v.tobytes()), "3f 3f 1f", "xyz", "normal", "mat")]
            )
            for k, v in np.load(O / "meshes.npz").items()
        }

    def image(self, i):
        objs, eye, aim, lens, danger, focus = scene(i)
        g = self.g
        self.target.clear(0.029, 0.027, 0.043, 1.0)
        g["eye"].value = tuple(eye)
        g["axes"].write(basis(eye, aim).T.astype("f").tobytes())
        g["lens"].value = lens
        g["danger"].value = danger
        centers = [p for k, p in objs if k in "KkPRQ"] + [(25, 25, 0)] * 3
        g["centers"].write(np.array(centers[:3], dtype="f").tobytes())
        for k, p in objs:
            g["shift"].value = p
            self.geo[k].render()
        im = Image.frombytes(
            "RGBA", self.target.size, self.target.read(components=4)
        ).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        d = np.linalg.norm(eye - focus) * 255 / 14
        mask = im.getchannel(3).point(
            [round(255 * smooth((abs(v - d) - 6) / 29)) for v in range(256)]
        )
        rgb = im.convert("RGB")
        return Image.composite(
            rgb.filter(ImageFilter.GaussianBlur(self.w / 104)), rgb, mask
        )


if __name__ == "__main__":
    test = "test" in sys.argv
    frames = (
        [0, 58, 103, 179, 193, 249, 294, 604, 1003, 1187, 1229, 1439]
        if test
        else [
            i
            for i in range(cfg["frames"])
            if [r for r in shots if r[0] <= i][-1][1] in camera
        ]
    )
    width = int(os.getenv("WIDTH", "1080"))
    out = O / "proof" if test else P / "plates"
    out.mkdir(exist_ok=True)
    cache = O / "camera.sha"
    key = digest(Path(__file__), O / "meshes.npz", shots, cfg, states, width, camera)
    if not test and (not cache.exists() or cache.read_text() != key):
        for p in out.glob("????.jpg"):
            p.unlink()
        cache.write_text(key)
    r = Stage(width)
    start = time.time()
    for j, f in enumerate(frames):
        dest = out / f"{f:04}.jpg"
        if dest.exists() and not test:
            continue
        a = r.image(f)
        a.save(dest.with_suffix(".tmp"), format="JPEG", quality=97, subsampling=0)
        dest.with_suffix(".tmp").replace(dest)
        if j % 30 == 0:
            print(f, time.time() - start, flush=True)
    print("seconds", time.time() - start, "frames", len(frames))
