"""Asientos en coordenadas del montaje. u, v son mm del alzado (v hacia abajo)."""
import FreeCAD as App
import Part

from .montaje import X0, Z0

V = App.Vector
MM = 25.4/72


def _p(u, y, v):
    return V(u-X0, y, Z0-v)


def _perfil(puntos):
    return Part.makePolygon(puntos + puntos[:1])


def _alzado(contorno, ancho):
    puntos = [_p(u, -ancho, v) for u, v in contorno]
    return Part.Face(_perfil(puntos)).extrude(V(0, 2*ancho, 0))


def _arco(u, b, h, plano, caida, pie):
    """Coronación y dos arcos Bézier tangentes al plano superior y a los flancos."""
    def punto(y, v):
        return _p(u, y, v)
    k = .55228475  # Aproximación cúbica de un cuarto de elipse.
    hombro = [(plano, h), (plano+k*(b-plano), h),
              (b, h+(1-k)*caida), (b, h+caida)]
    def curva(lado):
        c = Part.BezierCurve()
        c.setPoles([punto(lado*y, v) for y, v in hombro[::lado]])
        return c.toShape()
    a, d = punto(-b, pie), punto(b, pie)
    return Part.Wire([Part.makeLine(a, punto(-b, h+caida)), curva(-1),
                      Part.makeLine(punto(-plano, h), punto(plano, h)), curva(1),
                      Part.makeLine(punto(b, h+caida), d), Part.makeLine(d, a)])


def _cabina(piezas):
    # Una sola superficie antes de separar madera y cúpula: las juntas no
    # cambian la tangente. u, semiancho, v superior, semiplano y caída lateral.
    base = 740.6137
    # El panel arranca en el capó impreso (R6). Desde u=270 se recupera el
    # alzado original; el último arco se comparte con el dorso.
    # La segunda estación ajusta la tangente de salida del capó (6/23,5).
    estaciones = [(188.03, 36, 719.76, 30, 6), (202, 36.05, 716.327, 28.5, 5.5),
                  (217.1753, 36.15, 712.35, 23, 7.6), (242, 36.48, 705.95, 13, 14.4),
                  (270, 37.13, 700.16, 5, 21.7), (300, 37.9, 695.39, 2, 26),
                  (332, 38.49, 693.32, 2, 26.5), (370, 38.99, 692.92, 6, 19.3),
                  (400, 39.2, 694.12, 13, 11.1), (417, 39.24, 695.22, 15.68, 10.1)]
    techo = Part.makeLoft([_arco(*e, base) for e in estaciones], True, False, False, 3)
    frente = _alzado([(180, 670), (200, 670), (227.8252, base), (227.8252, 750),
                      (180, 750)], 50)
    # Línea de cierre trasera 846, sobre la inclinación de F2.
    pendiente = (416.9-406.5283)/(base-695.22)
    trasera = _alzado([(416.9+pendiente*(695.22-v), v) for v in (670, 750)] +
                       [(425, 750), (425, 670)], 50)
    panel = _alzado([(180, 670), (213, 670), (213, 721), (180, 730.43)], 50)
    piezas['TapaProa'] = techo.common(panel)
    frontal = techo.common(frente).common(_alzado([(213, 670), (235, 670), (235, 750),
                                                  (219, 750), (219, base), (213, 729)], 50))
    for lado in 'ID':
        frontal = frontal.cut(piezas['Costado'+lado])
    piezas['MarcoCabina'] = frontal
    piezas['Cupula'] = techo.cut(frente).cut(trasera)
    for lado in 'ID':
        piezas['Cupula'] = piezas['Cupula'].cut(piezas['Refuerzo'+lado])
    casco = techo.common(trasera)
    for nombre in ('CostadoI', 'CostadoD', 'RefuerzoI', 'RefuerzoD', 'F2a', 'F2b',
                   'ApoyoBajoI', 'ApoyoBajoD'):
        casco = casco.cut(piezas[nombre])
    # Descartar los recortes sueltos bajo las lengüetas de F2.
    piezas['MarcoTrasero'] = max(casco.Solids, key=lambda s: s.Volume)
    piezas['Dorso'] = Part.makeLoft([_arco(*e) for e in (
        (*estaciones[-1], 737.9),
        (713.28, 32.4, 709.36, 12.96, 10.1, 746.91),
        (1082, 17.35, 727, 7, 10.1, 758.1))], True, True)


def _deriva(piezas, cola):
    # Base de la deriva (864, 859) y prolongación del poste 873 hasta el talón.
    a, b, c = [(u*MM, v*MM) for u, v in [(3050.39, 2059.77), (3318.16, 2072.55),
                                         (3907.5, 2100.7)]]
    def altura(x):
        return a[1] + (x-a[0])*(b[1]-a[1])/(b[0]-a[0])
    # Lengüeta de 10 mm: asiento en el fondo de la U y tope contra su cara trasera.
    u4 = piezas['F4'].BoundBox.XMax + X0
    labio = _alzado([a, (u4, altura(u4)), (u4, Z0-100), (a[0], Z0-100)], 5)
    v4 = 742.8206 - (1204.2832-u4)*(742.8206-719.37589462)/(1204.2832-713.28)
    # Separar el poste fijo por la cara superior: el asiento puede bajar en vertical.
    poste = piezas['PosteCola'].optimalBoundingBox(False)
    asiento = _alzado([(u4, altura(u4)), b, c, (poste.XMax+X0, Z0-poste.ZMax),
                       (1361.6785, Z0-poste.ZMax),
                       (1361.6785, 755), (1204.2834, 752.7523), (1204.2832, 742.8206),
                       (u4, v4)], 18)
    planta = [(u4, 16.5), (1204.2832, 11.5), (1361.6785, 5), (1380, 5)]
    puntos = [_p(x, y, 850) for x, y in planta] + [_p(x, -y, 850) for x, y in planta[::-1]]
    asiento = asiento.common(Part.Face(_perfil(puntos)).extrude(V(0, 0, 150)))
    for lado in 'ID':
        asiento = asiento.cut(piezas['Costado'+lado])
        for nombre in ('S1', 'EstabAtaque', 'EstabFalsoAtaque', 'EstabLargSup', 'EstabSalida'):
            asiento = asiento.cut(cola[nombre+lado])
        # Proyectar también el flanco inclinado del larguero: debajo quedaba un gancho.
        for nombre in ('EstabLargSup', 'EstabFalsoAtaque'):
            for cara in cola[nombre+lado].Faces:
                if not cara.BoundBox.intersect(asiento.BoundBox):
                    continue
                u0, u1, v0, v1 = cara.ParameterRange
                if cara.normalAt((u0+u1)/2, (v0+v1)/2).z > .002:
                    asiento = asiento.cut(cara.extrude(V(0, 0, -15)))
    piezas['AsientoDeriva'] = asiento.fuse(labio).removeSplitter()

    # Bisel continuo de los dos cantos fijos. Conservar la coronación sobre el timón.
    u, v = 3938.26*MM, 1765.59*MM
    avance = V(c[0]-u, 0, v-c[1])*2
    for signo in (-1, 1):
        puntos = [_p(u+dx, signo*y, v) for dx, y in [(0, 3.5), (-2.5, 6), (2, 6), (2, 3.5)]]
        fresa = Part.Face(_perfil(puntos)).extrude(avance)
        cola['Deriva'] = cola['Deriva'].cut(fresa).removeSplitter()
        for nombre in ('AsientoDeriva', 'PosteCola'):
            piezas[nombre] = piezas[nombre].cut(fresa).removeSplitter()


def ajustar(piezas, cola):
    """Modificar ambos diccionarios in situ; cola ya debe estar en el registro de ensamblar."""
    _cabina(piezas)
    _deriva(piezas, cola)


CABINA = ('RemateCabina', 'MarcoCabina', 'Cupula', 'MarcoTrasero', 'Dorso')
_CAMBIOS = CABINA + ('F4', 'AsientoDeriva', 'Deriva', 'FondoCola', 'PosteCola', 'PatinCola')
_UNIONES = [('TapaProa', 'MarcoCabina'), ('MarcoCabina', 'Cupula'),
            ('Cupula', 'MarcoTrasero'), ('MarcoTrasero', 'Dorso'),
            ('Dorso', 'AsientoDeriva'), ('AsientoDeriva', 'Deriva')]


def comprobar_apoyos_cola(p):
    """Cadena de encolado del empenaje con la cubierta abierta."""
    pares = [('F4', 'AsientoDeriva', 150),
             ('PosteCola', 'AsientoDeriva', 97), ('PosteCola', 'FondoCola', 50),
             ('PatinCola', 'PosteCola', 210), ('PatinCola', 'FondoCola', 1360),
             ('AsientoDeriva', 'Deriva', 3024)]
    for lado in 'ID':
        pares.extend([('PosteCola', 'Costado'+lado, 276),
                      ('F4', 'Costado'+lado, 150), ('F4', 'ApoyoAlto'+lado, 29),
                      ('F4', 'ApoyoBajo'+lado, 29), ('AsientoDeriva', 'Costado'+lado, 500),
                      ('AsientoDeriva', 'S1'+lado, 1000), ('Costado'+lado, 'S1'+lado, 60),
                      ('Costado'+lado, 'EstabSalida'+lado, 35)])
    areas = {}
    for a, b, minimo in pares:
        area = Part.makeCompound(p[a].Faces).common(Part.makeCompound(p[b].Faces)).Area
        assert area > minimo, (a, b, area)
        areas[a+'_'+b] = round(area, 3)
    return areas


def _aire(inicio, fin, formas):
    """Longitud sin material en un segmento, sin sumar dos veces los solapes."""
    linea = Part.makeLine(inicio, fin)
    tramos = []
    for forma in formas:
        if linea.BoundBox.intersect(forma.BoundBox):
            for e in forma.common(linea).Edges:
                tramos.append(sorted((v.Point-inicio).Length for v in e.Vertexes))
    cubierto = ultimo = 0
    for a, b in sorted(tramos):
        cubierto += max(0, b-max(a, ultimo))
        ultimo = max(ultimo, b)
    return max(0, linea.Length-cubierto)


def comprobar_perfil(piezas):
    """Alzado del morro a la cabina: el marco de madera sobresalía en u=213."""
    def altura(u, y=1, nombres=CABINA):
        linea = Part.makeLine(_p(u, y, 760), _p(u, y, 670))
        return max(v.Point.z for n in nombres for v in piezas[n].common(linea).Vertexes)

    z = [altura(u) for u in (210, 213, 217.1753, 220, 230, 270, 300, 332)]
    assert all(a < b for a, b in zip(z, z[1:])), z
    assert abs(z[5]-139.73) < .05 and abs(z[7]-146.57) < .05, z
    assert z[-1] < altura(350) < 147.2 and altura(350) > altura(400) > altura(417)
    # Medir los cambios de pendiente sobre la coronación y ambos hombros.
    for y in (-30, 1, 30):
        for u in (213, 417):
            a, b, c = (altura(u+du, y) for du in (-.5, 0, .5))
            assert abs((c-b)-(b-a)) < .025, (u, y, a, b, c)
    # En el montaje reabierto, prolongar la tangente sobre los 0,5 mm de junta.
    for tapa, signo in (('CapoIzquierdo', -1), ('CapoServicio', 1)):
        if tapa not in piezas:
            continue
        for y in (signo, 34*signo):
            a, b = (altura(u, y, (tapa,)) for u in (187.43, 187.53))
            c, d = (altura(u, y) for u in (188.03, 188.13))
            assert abs(c-b-5*(b-a)) < .05, (tapa, y, b, c)
            assert abs((d-c)-(b-a)) < .002, (tapa, y, a, b, c, d)
    return z


FIJAS_TIMON = ('Deriva', 'AsientoDeriva', 'PosteCola', 'PatinCola')


def giro_timon(p, angulos):
    """Holgura a las piezas fijas al girar sobre el eje inclinado del trazo 872."""
    pie = _p(3885.90*MM, 0, 2366.72*MM)
    eje = _p(3940.23*MM, 0, 1769.82*MM) - pie
    libres = {}
    for angulo in angulos:
        timon = p['Timon'].copy()
        timon.rotate(pie, eje, angulo)
        libres[f'Timon{angulo}'] = min(timon.distToShape(p[k])[0] for k in FIJAS_TIMON if k in p)
    return libres


def medir(piezas, cola):
    """Medir también el estado inicial, sin exigir que existan los asientos."""
    todo = piezas | cola
    aire = {
        'frente': _aire(_p(212, 1, 720.5), _p(230, 1, 720.5), todo.values()),
        'traseraI': _aire(_p(405, -26, 726), _p(419, -26, 726), todo.values()),
        'traseraD': _aire(_p(405, 26, 726), _p(419, 26, 726), todo.values()),
    }
    for u, v in ((1100, 726), (1200, 731), (1300, 736), (1355, 739), (1370, 739)):
        aire[f'deriva{u}'] = _aire(_p(u, 1, v), _p(u, 1, v+10), todo.values())
    areas = {}
    for a, b in _UNIONES:
        if a == 'TapaProa' and 'RemateCabina' in todo:
            a = 'RemateCabina'
        areas[a+'_'+b] = (Part.makeCompound(todo[a].Faces).common(Part.makeCompound(todo[b].Faces)).Area
                          if a in todo and b in todo else 0.)
    cruces = {}
    cajas = {k: s.optimalBoundingBox(False) for k, s in todo.items()}
    for n in _CAMBIOS:
        if n not in todo:
            continue
        pieza = todo[n]
        for k, otro in todo.items():
            if k == n or (k in _CAMBIOS and k < n) or not cajas[n].intersect(cajas[k]):
                continue
            volumen = sum(s.Volume for s in pieza.common(otro).Solids)
            if volumen > .001:
                cruces[n+'_'+k] = volumen
    fijas = [todo[k] for k in FIJAS_TIMON if k in todo]
    libres = {k: min(s.distToShape(cola[k])[0] for s in fijas)
              for k in ('Timon', 'ElevadorI', 'ElevadorD')}
    libres.update(giro_timon(todo, (-40, 40)))
    return dict(aire_mm=aire, apoyo_mm2=areas, cruces_mm3=cruces, libres_mm=libres)


def validar(piezas, cola):
    """Exigir continuidad, contacto superficial y separación de los mandos."""
    todo = piezas | cola
    for k in _CAMBIOS:
        s = todo[k]
        assert s.isValid() and len(s.Solids) == 1 and s.Volume > 0, k
    datos = medir(piezas, cola)
    if 'RemateCabina' in piezas:
        datos['perfil_mm'] = comprobar_perfil(piezas)
    datos['cola_sin_dorso_mm2'] = comprobar_apoyos_cola(todo)
    assert max(datos['aire_mm'].values()) < .001, datos
    assert min(datos['apoyo_mm2'].values()) > 1, datos
    assert datos['apoyo_mm2']['AsientoDeriva_Deriva'] > 3024, datos
    assert not datos['cruces_mm3'], datos
    assert min(datos['libres_mm'].values()) > .1, datos
    return datos
