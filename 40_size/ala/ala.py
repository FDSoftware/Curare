"""Curare 40 · reconstrucción en mm. build(doc) no guarda ni cierra documentos."""
from bisect import bisect_right
from importlib.util import module_from_spec, spec_from_file_location
from math import acos, atan, cos, degrees, hypot, pi, sin
from pathlib import Path
import csv
import sys
from types import SimpleNamespace
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
LASER = HERE.parent / "laser" / "ala"
STATIONS = (0, 36, 88, 110, 183, 257, 330, 403, 477, 551, 625, 699)
NAMES = ("Raiz", "W4", "ApoyoUnion", "W5", "W6", "W7", "W8", "W9",
         "W10", "W11", "W12", "W13")
SPAN = 725
# Cara exterior de W13 (balsa de 2 mm); aquí terminan las pieles y empieza W14.
TIP_JOINT_Y = STATIONS[-1] + 1
U = (0, .025, .05, .10, .16, .22, .30, .37, .45, .55, .65, .75, .85, .92, 1)
# Nudos MK comunes; las muestras relativas conservan los hombros .025/.85.
SKIN_U = (.05, .10, .16, .22, .30, .37, .45, .55, .65, .75, .80)
SKIN_T = (.004, .97, .997)
# Ordenadas adimensionales respecto a la cuerda de cada vista.
ROOT = ((0,.0295,.043,.059,.0713,.0773,.0813,.081,.0765,.0675,.0547,.0399,.0244,.0124,0),
        (0,-.0258,-.0388,-.0563,-.0674,-.0752,-.0813,-.0848,-.0802,-.0717,-.0595,-.0425,-.0298,-.0141,0))
DD = ((0,.0275,.0392,.056,.0687,.075,.0782,.0786,.0736,.0656,.05,.0402,.0234,.0126,0),
      (0,-.0289,-.0407,-.0561,-.0681,-.0765,-.0797,-.0812,-.0732,-.0683,-.0522,-.0385,-.0235,-.0126,0))
TUBES = ((121,12,10,14), (200,8,6,10))  # X, Øext/int tubo, Øext vaina
SLEEVE_LENGTH = 89.5
TUBE_LENGTH = 178
# Lengüeta derecha (la izquierda se refleja en Y): X inicial, |Y| inicial, planta X × Y.
TAB_X, TAB_Y, TAB_LENGTH, TAB_WIDTH = 295, 1, 20, 22
M4_X, M4_Y, M4_RADIUS = 308, 12, 2.25
HATCHES = ((204,146,48.6,38.6), (194,443,54.6,52.6))  # X, |Y|, ancho X, largo Y
CONDUITS = ((186,146), (174,443))
TIP_Y = (699,708,717,722,725)
TIP_LE = (82,86,95,107,130)
TIP_TE = (283,281,280,279,278)


def _alma():
    name = "curare_ala_alma"
    if name not in sys.modules:
        spec = spec_from_file_location(name, HERE / "alma.py")
        module = module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


def _geometry():
    return sys.modules.get(__name__) or SimpleNamespace(**globals())


def interp(x, xs, values):
    i = max(0, min(bisect_right(xs, x)-1, len(xs)-2))
    t = max(0, min(1, (x-xs[i])/(xs[i+1]-xs[i])))
    return values[i]*(1-t) + values[i+1]*t


def edges(y):
    y = abs(y)
    if y > 699:
        return interp(y,TIP_Y,TIP_LE), interp(y,TIP_Y,TIP_TE)
    # Quiebre del borde de fuga exterior, visible en planta.
    return 82*y/699, interp(y,(0,625,699),(320,298,283))


def offset(u, y, face):
    y = abs(y)
    le, te = edges(y)
    mix = min(y/257, 1)
    a = interp(u,U,ROOT[face])
    b = interp(u,U,DD[face])
    tip = interp(y,TIP_Y,(1,.96,.80,.59,.08))
    return (te-le)*((1-mix)*a + mix*b)*tip


def bottom_depth(y):
    return -min(offset(u,y,1) for u in U)


def fitted_slope():
    lo, hi = 0, .06
    for i in range(32):
        mid = (lo+hi)/2
        if setup(mid)[0] < 55:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


# La componente de espesor es independiente de la pendiente de la cuerda.
H0 = bottom_depth(0)
SUPPORT_OFFSET = min((H0-bottom_depth(y))/y for y in range(1,SPAN+1))


def setup(slope):
    """Despeje del intradós en la unión W13/W14 con el panel opuesto apoyado."""
    angle = atan(slope+SUPPORT_OFFSET)
    y = TIP_JOINT_Y
    height = (y*slope + H0-bottom_depth(y))*cos(angle) + y*sin(angle)
    return height, angle


SLOPE = fitted_slope()


def chord_z(y):
    return abs(y)*SLOPE


def surf(x,y,face):
    le,te = edges(y)
    return chord_z(y)+offset((x-le)/(te-le),y,face)


def lower(x,y):
    return surf(x,y,1)


def hinge(y):
    return 289 - 26*abs(y)/699, chord_z(y)


def spar(y):
    if y > 625:
        # A planar one-piece web cannot follow the trailing-edge kink at 625.
        # Carry the established root–625 spar axis straight through W13.
        return spar(0) + y * (spar(625) - spar(0)) / 625
    le,te = edges(y)
    return le+.256*(te-le)


def alma_spar_band(y,face):
    a,b = spar(y),spar(y)+5
    bottom,top = _alma()._levels(_geometry(),y)
    # Keep outer faces on the airfoil; plane each inner face to the
    # matching horizontal alma edge at the same loft station.
    if face == 0:
        return [(a,surf(a,y,0)-2),(b,surf(b,y,0)-2),(b,top),(a,top)]
    return [(a,lower(a,y)+2),(b,lower(b,y)+2),(b,bottom),(a,bottom)]


def path(a,b,y,face, inset=0):
    le,te = edges(y)
    xx = [a] + [le+u*(te-le) for u in U if a+.001 < le+u*(te-le) < b-.001] + [b]
    return [(x,surf(x,y,face)+inset) for x in xx]


def skin_solid(face,stations,depth):
    """La misma superficie exterior sirve para piel, película y molde de NBD3."""
    import FreeCAD as App
    import Part
    V = App.Vector

    def section(y):
        le,te = edges(y)
        a,b = le+7,hinge(y)[0]-10
        xx = sorted({a,b,*(le+u*(te-le) for u in SKIN_U),
                     *(a+t*(b-a) for t in SKIN_T)})
        outer = [V(x,y,surf(x,y,face)) for x in xx]
        inner = [V(p.x,p.y,p.z+depth) for p in outer]
        return outer,inner

    rows = [section(y) for y in stations]
    faces = []

    def triangle(a,b,c):
        if (b-a).cross(c-a).Length > 1e-8:
            faces.append(Part.Face(Part.makePolygon([a,b,c,a])))

    def cap(points):
        clean = []
        for point in points:
            if not clean or (point-clean[-1]).Length > 1e-8:
                clean.append(point)
        if len(clean)>1 and (clean[0]-clean[-1]).Length<1e-8:
            clean.pop()
        if len(clean)>=3:
            faces.append(Part.Face(Part.makePolygon(clean+[clean[0]])))

    for (outer0,inner0),(outer1,inner1) in zip(rows,rows[1:]):
        for i in range(len(outer0)-1):
            a,b,c,d = outer0[i],outer0[i+1],outer1[i+1],outer1[i]
            e,f,g,h = inner0[i],inner0[i+1],inner1[i+1],inner1[i]
            if face == 0:
                triangle(a,b,c); triangle(a,c,d)
                triangle(e,g,f); triangle(e,h,g)
            else:
                triangle(a,c,b); triangle(a,d,c)
                triangle(e,f,g); triangle(e,g,h)
        for i in (0,len(outer0)-1):
            a,b,c,d = outer0[i],outer1[i],inner1[i],inner0[i]
            if (i==0 and face==1) or (i==len(outer0)-1 and face==0):
                a,b,c,d = d,c,b,a
            triangle(a,b,c); triangle(a,c,d)
    for end,(outer,inner) in enumerate((rows[0],rows[-1])):
        points = outer+inner[::-1]
        cap(points[::-1] if end==0 else points)
    return Part.makeSolid(Part.makeShell(faces))


def calado_tren():
    """Prisma de corte escalonado del tren principal D, para piel y plantilla."""
    import Part
    from FreeCAD import Vector

    z0, depth = -40, 80
    # Holgura local del barrido tras elevar el pivote; la rueda es Ø57,15.
    wheel = Part.makeCylinder(34, depth, Vector(140,147,z0))
    # Reserva alargada para muelle/pata, distinta del paso circular de rueda.
    leg = Part.makeBox(24, 94, depth, Vector(119.5,145,z0))
    # La ventana de brida deja libres los cuatro taladros desde el intradós;
    # la prolongación estrecha despeja el cuerpo hacia la punta.
    flange = Part.makeBox(43, 36, depth, Vector(118.5,205.5,z0))
    housing = Part.makeBox(19, 74, depth, Vector(130.5,206,z0))
    return wheel.fuse(leg).fuse(flange).fuse(housing).removeSplitter()


# Centros de las chapas de 1,5 contra las caras de las costillas de 2.
W6, W7, W8 = STATIONS[NAMES.index("W6"):NAMES.index("W8")+1]
DOUBLERS = (("W15_refuerzo", W6+1.75), ("W16_refuerzo", W7-1.75),
            ("W17_refuerzo", W7+1.75), ("W18_refuerzo", W8-1.75))
TRAIN_RAIL_STATIONS = (W6, W7, W8) + tuple(y for _, y in DOUBLERS)


def _rail_notches(poly,y):
    if y not in TRAIN_RAIL_STATIONS:
        return poly
    import bancada_tren as bancada
    geometry = _geometry()
    pockets = [(lo,hi,max(bancada.bottom(geometry,x,y+dy)
                          for x in (lo,hi) for dy in (-1,0,1))
                      +bancada.RAIL_HEIGHT+.2) for lo,hi in bancada.RAILS]
    if abs(y-W7) <= 1.75:
            # El techo elevado también deja salir la caja del principal desde abajo.
            pockets.append((130.5,149.5,11.5))
    for lo,hi,top in sorted(pockets):
        if not poly[0][0] < lo < hi < poly[-1][0]:
            continue
        slot = [(lo,lower(lo,y)+2),(lo,top),(hi,top),(hi,lower(hi,y)+2)]
        poly = [p for p in poly if p[0]<lo]+slot+[p for p in poly if p[0]>hi]
    return poly


def rib(y, limited=False):
    le,te = edges(y)
    a,b = le+10,hinge(y)[0]-10
    s = spar(y)
    if limited:  # Refuerzo local de tren entre larguero y carriles.
        a,b = s+5, 173
    sides = []
    for face,sign in ((0,-1),(1,1)):
        level = lambda x: surf(x,y,face)+sign*2
        if limited:
            pts = path(a,b,y,face,sign*2)
        else:
            pts = path(a,s,y,face,sign*2)
            pts += [(s,level(s)+sign*10),(s+5,level(s+5)+sign*10)]
            if y == 1.5 and face == 0:
                pts += path(s+5,93.8,y,face,sign*2)
                pts += [(93.8,14.8),(109.2,14.8)]
                pts += path(109.2,b,y,face,sign*2)
            else:
                pts += path(s+5,b,y,face,sign*2)
        if face == 1 and W6 <= y <= W6+1.75:
            # Pata entre W6 y su duplicador W15. Radios en el fondo de la muesca.
            relief = [(133.5,level(133.5))]
            for center,begin in ((135,pi),(145,pi/2)):
                for i in range(7):
                    ang = begin-i*pi/12
                    relief.append((center+1.5*cos(ang),-12+1.5*sin(ang)))
            relief.append((146.5,level(146.5)))
            pts = [p for p in pts if p[0]<133.5]+relief+[p for p in pts if p[0]>146.5]
        if face == 1:
            pts = _rail_notches(pts,y)
        sides.append(pts)
    notch = []
    if limited:
        # La vaina cruza el borde posterior del refuerzo: muesca, no taladro.
        x,r = 174,3.2
        angle = acos((b-x)/r)
        for i in range(21):
            phi = angle+(2*pi-2*angle)*i/20
            notch.append((x+r*cos(phi),chord_z(y)+r*sin(phi)))
    return sides[0]+notch+sides[1][::-1]


def parts():
    """Registro común al CAD y al láser; polígonos X,Z, taladros X,Z,R."""
    alma = _alma()

    for i,(name,station) in enumerate(zip(NAMES,STATIONS)):
        ply = i <= 2
        thick = 3 if ply else 2
        y = thick/2 if station == 0 else station
        holes = [(x,0,od/2+.1) for x,_,_,od in TUBES if station <= 88]
        holes += [(x,chord_z(y),3.2) for x,end in CONDUITS if station < end]
        poly = alma.perfil_costilla(_geometry(),name,y,thick,rib(y))
        yield name, y, thick, "abedul" if ply else "balsa", poly, holes
    for name,y in DOUBLERS:
        yield name,y,1.5,"abedul",rib(y,True),[]
    for x,od,_,sleeve in TUBES:
        h = sleeve/2+4
        yield f"TopeFondo{od}",91,3,"abedul",[(x-h,-h),(x+h,-h),(x+h,h),(x-h,h)],[]


def export_laser():
    alma = _alma()

    LASER.mkdir(parents=True,exist_ok=True)
    rows = []
    jobs = {}
    for name,y,t,wood,poly,holes in parts():
        jobs.setdefault((wood,t),[]).append((name,poly,holes,"X (cuerda)"))
    jobs.setdefault(("abedul",alma.THICKNESS),[]).append(
        ("AlmaContinua",alma.perfil(_geometry()),[],"E (envergadura)"))
    # En la plancha Y es horizontal; el taladro está centrado entre cantos laterales.
    jobs.setdefault(("abedul",2),[]).append(("LenguetaM4",
        [(0,0),(TAB_WIDTH,0),(TAB_WIDTH,TAB_LENGTH),(0,TAB_LENGTH)],
        [(M4_Y-TAB_Y,M4_X-TAB_X,M4_RADIUS)],"Y (transversal)"))
    jobs.setdefault(("abedul",3),[]).append(("PuenteRetencion",
        [(-25,94),(25,94),(25,109),(-25,109)],[(-18,101,1.6),(18,101,1.6)],"Y (transversal)"))
    jobs.setdefault(("abedul",1.5),[]).append(("TapaTuerca",
        [(11,94),(25,94),(25,108),(11,108)],[(18,101,2)],"Y (transversal)"))
    # Separar por veta para que el lado largo del tablero siga el eje horizontal.
    for (wood,t),items in jobs.items():
        for grain in sorted({item[3] for item in items}):
            family = {"X":"costillas","Y":"union","Z":"almas","E":"almas"}[grain[0]]
            filename = f"{wood}_{t:g}mm_{family}.svg"
            root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg")
            x0=y0=3
            maxh=maxw=0
            for name,poly,holes,direction in items:
                if direction != grain:
                    continue
                for side in (("unica",) if name == "PuenteRetencion" else ("D","I")):
                    points = [(z,x) for x,z in poly] if grain.startswith("Z") else poly
                    xmin,ymin = map(min,zip(*points))
                    xmax,ymax = map(max,zip(*points))
                    w,h = xmax-xmin,ymax-ymin
                    if x0+w > 610:
                        x0,y0,maxh = 3,y0+maxh+4,0
                    g = ET.SubElement(root,"g",id=f"{name}_{side}",fill="none",stroke="black",
                                      attrib={"stroke-width":".08"})
                    xy = lambda x,z: f"{x0+x-xmin:.4f},{y0+z-ymin:.4f}"
                    ET.SubElement(g,"polygon",points=" ".join(xy(x,z) for x,z in points))
                    for x,z,r in holes:
                        cx,cy = xy(x,z).split(",")
                        ET.SubElement(g,"circle",cx=cx,cy=cy,r=str(r))
                    rows.append((filename,name,side,t,grain,round(x0,2),round(y0,2)))
                    x0 += w+4
                    maxw,maxh = max(maxw,x0),max(maxh,h)
            height = y0+maxh+3
            root.attrib.update(width=f"{maxw:.3f}mm",height=f"{height:.3f}mm",
                               viewBox=f"0 0 {maxw:.3f} {height:.3f}")
            ET.indent(root)
            ET.ElementTree(root).write(LASER/filename,encoding="utf-8",xml_declaration=True)
    # Doce paños con margen: antes de calar tapas o tren se conforman y enrasan.
    filename = "balsa_2mm_panos_sobremedida.svg"
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg")
    row = 3
    for face,side_name in enumerate(("Sup","Inf")):
        for strip in range(3):
            for side in ("D","I"):
                limits = []
                for y in (0,110,257,443,625,700):
                    a,b = edges(y)[0]+7,hinge(y)[0]-10
                    outline = path(a,b,y,face)
                    arc = sum(hypot(q[0]-p[0],q[1]-p[1]) for p,q in zip(outline,outline[1:]))
                    limits.append((y,a+arc*strip/3-3,a+arc*(strip+1)/3+3))
                poly = [(y,z) for y,z,_ in limits]+[(y,z) for y,_,z in reversed(limits)]
                ymin,ymax = min(z for _,z in poly),max(z for _,z in poly)
                name = f"Pano{side_name}{strip+1}"
                # 3 mm de sobremedida en cada extremo y junta; ajustar al encolar.
                points = " ".join(f"{(y+6+(-3 if y==0 else 3 if y==700 else 0)):.3f},{z-ymin+row:.3f}"
                                  for y,z in poly)
                ET.SubElement(root,"polygon",id=name+side,points=points,fill="none",stroke="black",
                              attrib={"stroke-width":".08"})
                rows.append((filename,name,side,2,"Y (envergadura)",3,round(row,2)))
                row += ymax-ymin+4
    root.attrib.update(width="712mm",height=f"{row:.3f}mm",viewBox=f"0 0 712 {row:.3f}")
    ET.indent(root)
    ET.ElementTree(root).write(LASER/filename,encoding="utf-8",xml_declaration=True)
    with (LASER/"indice.csv").open("w",newline="") as f:
        out = csv.writer(f)
        out.writerow(("archivo","pieza","mano","espesor_mm","veta_paralela_horizontal",
                      "inicio_x_mm","inicio_y_mm"))
        out.writerows(rows)
    from bancada_tren import export_laser as exportar_carriles
    exportar_carriles(LASER/"indice.csv",LASER)


def build(doc):
    import FreeCAD as App
    import Part
    V = App.Vector
    group = doc.addObject("App::DocumentObjectGroup","Ala")

    def wire(y,p):
        pts = [V(x,y,z) for x,z in p]
        return Part.makePolygon(pts+pts[:1])

    def loft(fn,stations):
        # Un mismo número de vértices evita correspondencias ambiguas en OCC.
        return Part.makeLoft([wire(y,fn(y)) for y in stations],True,True)

    def cyl(x,y,z,r,length):
        return Part.makeCylinder(r,length,V(x,y,z),V(0,1,0))

    def add(parent,key,shape):
        obj = doc.addObject("Part::Feature",key)
        obj.Shape = shape
        parent.addObject(obj)
        return obj

    panels = []
    for side in ("D","I"):
        panel = doc.addObject("App::DocumentObjectGroup","Semiala"+side)
        group.addObject(panel)
        panels.append(panel)

    def pair(name,shape):
        add(panels[0],name+"D",shape)
        add(panels[1],name+"I",shape.mirror(V(0,0,0),V(0,1,0)))

    for name,y,t,wood,poly,holes in parts():
        solid = Part.Face(wire(y-t/2,poly)).extrude(V(0,t,0))
        for x,z,r in holes:
            solid = solid.cut(cyl(x,y-t,z,r,2*t))
        pair(name,solid)
    pair("AlmaContinua",_alma().forma(_geometry()))

    def core(y,a,b,inset=0):
        xx = [a+(b-a)*i/15 for i in range(16)]
        top = [(x,surf(x,y,0)-inset) for x in xx]
        bot = [(x,lower(x,y)+inset) for x in reversed(xx)]
        # El BA/BS puede ser un solo punto.
        if top[-1] == bot[0]:
            bot = bot[1:]
        if top[0] == bot[-1]:
            bot.pop()
        return top+bot

    stations = (0,110,257,443,625,699,TIP_JOINT_Y)
    spar_stations = _alma().loft_stations(_geometry())
    for face,label,sign in ((0,"Superior",-1),(1,"Inferior",1)):
        skin = skin_solid(face,stations,sign*2)
        if face:
            for x,y,w,h in HATCHES:
                skin = skin.cut(Part.makeBox(w,h,90,V(x-w/2,y-h/2,-45)))
            skin = skin.cut(calado_tren())
        else:
            skin = skin.cut(Part.makeBox(21,28,30,V(91,0,10)))
            # Cierre consumible único sobre la junta. Se retira antes de los M3.
            film = skin_solid(0,stations[:2],.08).common(Part.makeBox(31,34,40,V(86,0,0)))
            add(group,"CierreAccesoFilm",film.fuse(film.mirror(V(0,0,0),V(0,1,0))).removeSplitter())
            for x,_ in CONDUITS:
                skin = skin.cut(Part.makeCylinder(2.5,50,V(x,8,0)))
                # Pasacables blando: la ranura de los dos labios sigue la piel real.
                z = surf(x,8,0)
                grommet = Part.makeCylinder(3.7,5.6,V(x,8,z-3.8)).cut(skin)
                grommet = grommet.cut(Part.makeCylinder(1.8,7,V(x,8,z-4)))
                pair("Pasacables"+str(x),grommet)
        # Sólo fusionar facetas coplanares; conservar los quiebres entre paños.
        skin = skin.removeSplitter()
        pair("Piel"+label,skin)
        pair("Larguero"+label,loft(lambda y:alma_spar_band(y,face),spar_stations))
    pin = Part.makeCylinder(3,61,V(-11,17.5,0),V(1,0,0))
    pin_bore = Part.makeCylinder(3.05,61.2,V(-11.1,17.5,0),V(1,0,0))
    pair("BordeAtaque",loft(lambda y:core(y,edges(y)[0],edges(y)[0]+7),stations).cut(pin_bore))
    pair("FalsoAtaque",loft(lambda y:core(y,edges(y)[0]+7,edges(y)[0]+10,2),stations).cut(pin_bore))
    def carrier(y):
        a,b = edges(y)[0]+10,spar(y)+3
        return [(a,-6),(b,-6),(b,6),(a,6)]
    pair("SoporteTeton",loft(carrier,(11.5,23.5)).cut(pin_bore))
    pair("TetonHaya",pin)
    pair("LargueroTrasero",loft(lambda y:core(y,hinge(y)[0]-10,hinge(y)[0]),stations))
    # Puntera tallada: el último tramo ya no lleva costilla ni largueros.
    pair("W14Puntera",loft(lambda y:core(y,*edges(y)),(TIP_JOINT_Y,)+TIP_Y[1:]))

    def movable(y,end):
        h,z = hinge(y)
        half_top,half_bot = surf(h,y,0)-z,lower(h,y)-z
        return [(h+.8,z),(h+3.3,z+half_top),(end,z+.5),(end,z-.5),(h+5.6,z+half_bot)]

    fixed = loft(lambda y:core(y,hinge(y)[0],edges(y)[1]),(0,58))
    tongue = Part.makeBox(TAB_LENGTH,TAB_WIDTH,2,V(TAB_X,TAB_Y,-1))
    bore = Part.makeCylinder(M4_RADIUS,80,V(M4_X,M4_Y,-40))
    fixed = fixed.cut(tongue).cut(bore)
    fixed = fixed.cut(Part.makeCylinder(5.5,39,V(M4_X,M4_Y,-40)))
    pair("WC4Centro",fixed)
    pair("LenguetaM4",tongue.cut(bore))
    pair("Flap",loft(lambda y:movable(y,hinge(y)[0]+50.8),(59,209)))
    pair("Aleron",loft(lambda y:movable(y,edges(y)[1]),(210,443,625,698.7)))
    from bancada_tren import build as build_tren
    build_tren(_geometry(),doc)
    for x,od,id_,sleeve in TUBES:
        tube = cyl(x,-TUBE_LENGTH/2,0,od/2,TUBE_LENGTH).cut(cyl(x,-90,0,id_/2,180))
        obj = add(group,"Tubo"+str(od),tube)
        obj.Label = f"Tubo desmontable de carbono Ø{od}/{id_} × {TUBE_LENGTH}"
        obj.addProperty("App::PropertyString","MaterialEspecificado")
        obj.MaterialEspecificado = "Compuesto de fibra de carbono/epoxi"
        pair("Vaina"+str(od),cyl(x,0,0,sleeve/2,SLEEVE_LENGTH).cut(cyl(x,-1,0,od/2+.10,92)))

    # Puente independiente del carbono. La carga lateral se transmite por ambos M3.
    bridge = Part.makeBox(15,50,3,V(94,-25,15))
    for y in (-18,18):
        bridge = bridge.cut(Part.makeCylinder(1.6,5,V(101,y,14)))
    add(group,"PuenteRetencion",bridge)

    def anchor(y):
        a = spar(y)+5
        return [(a,3),(111,3),(111,15),(a,15)]

    def hexagon(af,z,height):
        r = af/(2*cos(pi/6))
        pts = [V(101+r*cos(i*pi/3),18+r*sin(i*pi/3),z) for i in range(6)]
        return Part.Face(Part.makePolygon(pts+pts[:1])).extrude(V(0,0,height))

    block = loft(anchor,(3,34.5)).cut(hexagon(5.7,2.9,4.2))
    block = block.cut(Part.makeCylinder(1.65,14,V(101,18,2)))
    pair("AnclajeHaya",block)
    pair("TuercaAutofrenanteM3",hexagon(5.5,3.1,4).cut(Part.makeCylinder(1.51,6,V(101,18,2))))
    keeper = Part.makeBox(14,14,1.5,V(94,11,1.5)).cut(Part.makeCylinder(2,2,V(101,18,1.25)))
    pair("TapaTuerca",keeper)
    washer = Part.makeCylinder(3.5,.5,V(101,18,18)).cut(Part.makeCylinder(1.6,1,V(101,18,17.8)))
    pair("ArandelaM3",washer)
    bolt = Part.makeCylinder(1.5,16,V(101,18,2.5)).fuse(Part.makeCylinder(2.75,2.5,V(101,18,18.5)))
    pair("TornilloM3x16",bolt)
    return group


def export_guides():
    import FreeCAD as App
    import Part
    import MeshPart
    V = App.Vector
    out = HERE/"guias"
    out.mkdir(exist_ok=True)
    # Guía temporal sobre tablero; dos copias, mandriles largos de Ø12 y Ø8.
    jig = Part.makeBox(111,12,50,V(105,0,0))
    for x,od,_,_ in TUBES:
        jig = jig.cut(Part.makeCylinder(od/2+.15,14,V(x,-1,40),V(0,1,0)))
    for x in (110,211):
        jig = jig.cut(Part.makeCylinder(1.6,51,V(x,6,-.5)))
    shapes = {"alineador_dos_mandriles_x2":jig}
    # Montar en tablero plano, cara marcada por la estación; apoyan sobre piel.
    for y in (36,699):
        le,te = edges(y)
        a,b = le+.13*(te-le),le+.68*(te-le)
        pts = [(a,0),(b,0)]+[(x,z+40) for x,z in reversed(path(a,b,y,1))]
        contour = [V(x,0,z) for x,z in pts]
        cradle = Part.Face(Part.makePolygon(contour+contour[:1])).extrude(V(0,4,0))
        shapes[f"cuna_Y{y}_x2"] = cradle.fuse(Part.makeBox(b-a,12,2,V(a,-4,0))).removeSplitter()
    for name,solid in shapes.items():
        assert solid.isValid() and len(solid.Solids)==1
        mesh = MeshPart.meshFromShape(Shape=solid,LinearDeflection=.045,AngularDeflection=.12,Relative=False)
        assert mesh.isSolid() and mesh.Volume>0
        mesh.write(str(out/(name+".stl")))


def export_control_patterns():
    """Plantillas 1:1 para serrar los cuatro macizos y tallar su sección."""
    root = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="535mm",
                      height="260mm",viewBox="0 0 535 260")
    row = 4
    for flap,stations in ((True,(59,209)),(False,(210,443,625,698.7))):
        for side in ("D","I"):
            front = [(y,hinge(y)[0]+.8) for y in stations]
            rear = [(y,hinge(y)[0]+50.8 if flap else edges(y)[1]) for y in stations]
            outline = front+list(reversed(rear))
            x0 = min(x for _,x in outline)
            xy = [(y-stations[0]+4,x-x0+row) for y,x in outline]
            name = ("Flap" if flap else "Aleron")+side
            ET.SubElement(root,"polygon",id=name,fill="none",stroke="black",
                          points=" ".join(f"{u:.3f},{v:.3f}" for u,v in xy),
                          attrib={"stroke-width":".10"})
            label = ET.SubElement(root,"text",x="15",y=str(row+20),attrib={"font-size":"4"})
            label.text = name+" · veta paralela a Y"
            row += max(x for _,x in outline)-x0+5
    root.set("height",f"{row:.2f}mm")
    root.set("viewBox",f"0 0 535 {row:.2f}")
    ET.indent(root)
    ET.ElementTree(root).write(HERE/"plantillas_macizos_mandos.svg",encoding="utf-8",xml_declaration=True)


if __name__ == "__main__":
    export_laser()
    export_guides()
    export_control_patterns()
