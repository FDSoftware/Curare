"""Recorte y patrón del O.S. MAX-55AX; cotas nominales en mm."""
LARGO = 60
ANCHO = 10
ESPESOR = 2
PASO = 17.5
ENTRE_FILAS = 44
DIAMETRO = 3.2
# Desplazar sólo el metal hacia fuera: 37 mm de luz para el cárter de 36.
DESFASE = 1.5


def montar(add, centro, incidencia, side, mm, cuadernas):
    import FreeCAD as App
    import Part
    from math import degrees

    V = App.Vector
    # Local: X a popa, Y a estribor, Z arriba. Primero empujes, luego datum alar.
    rot = (App.Rotation(V(0, 1, 0), -degrees(incidencia))
           * App.Rotation(V(0, 0, 1), -1.5)
           * App.Rotation(V(0, 1, 0), -2))
    registro = App.Placement(V(*centro), rot)
    def seccion(puntos):
        return Part.makePolygon(puntos + puntos[:1])

    for numero, signo in [(1, 1), (2, -1)]:
        altura = signo * ENTRE_FILAS / 2
        pieza = Part.makeBox(LARGO, ESPESOR, ANCHO,
                             V(-LARGO / 2, -ESPESOR / 2, altura + signo * DESFASE - ANCHO / 2))
        for x in (-PASO / 2, PASO / 2):
            broca = Part.makeCylinder(DIAMETRO / 2, ESPESOR, V(x, -ESPESOR / 2, altura),
                                      V(0, 1, 0))
            pieza = pieza.cut(broca)
        pieza.Placement = registro
        add(f"PletinaMotor{numero}", f"Pletina de dural · EM{numero}", pieza, (.72, .75, .78))

        # Cajas rectas en los 3 mm de cada cuaderna para corte normal a la chapa.
        # v superior/inferior: adaptación del perfil de A–A y B–B al 55AX.
        def estacion(u, y, arriba, abajo):
            return seccion([V(*side(u, v, borde)) for borde, v in
                            [(y, abajo), (y, arriba), (y-12, arriba), (y-12, abajo)]])

        f1, f2, cola = (((3704,3732), (3607,3657), (3578,3603)) if signo > 0 else
                        ((3910,3938), (3950,3998), (3976,4001)))
        perfiles = [estacion(u,-2,*f1) for u in (345,345+3/mm)]
        bajo = altura + signo * DESFASE - ANCHO/2
        for x in (-LARGO/2,LARGO/2):
            perfiles.append(seccion([registro.multVec(V(x,y,z)) for y,z in
                                     [(-1,bajo),(-1,bajo+ANCHO),(-13,bajo+ANCHO),(-13,bajo)]]))
        perfiles.extend(estacion(u,-5,*f2) for u in (925,925+3/mm))
        perfiles.extend(estacion(u,-8,*cola) for u in (1025,1728,1728+3/mm))
        madera = Part.makeLoft(perfiles, True, True).removeSplitter()
        for x in (-PASO/2,PASO/2):
            broca = Part.makeCylinder(DIAMETRO/2, 14, V(x,-14,altura), V(0,1,0))
            broca.Placement = registro.multiply(broca.Placement)
            madera = madera.cut(broca)
        for marco in cuadernas:
            marco.Shape = marco.Shape.cut(madera).removeSplitter()
        add(f"EM{numero}", f"EM{numero} · larguero de madera dura", madera, (.64,.43,.25))
