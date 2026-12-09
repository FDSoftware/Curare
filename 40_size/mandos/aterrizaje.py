"""Medición de la configuración de aterrizaje con el ala cargada en FreeCAD."""
import FreeCAD as App
import mandos as m


def verificar(doc):
    V = App.Vector
    _,x,y,_,_ = m.LAYOUT[0]
    seat = m.seat_placement(App,m.lower,x,y)
    servo = m.SERVOS["Flap"]
    center = seat.multVec(servo.journal(V))
    pin = seat.multVec(servo.journal(V)-V(0,0,servo.radius))
    axis = seat.Rotation.multVec(V(0,1,0))
    hx,hz = m.hinge(pin.y)
    pivot = V(hx,pin.y,hz)
    hx1,hz1 = m.hinge(pin.y+1)
    h_axis = V(hx1-hx,1,hz1-hz)
    h_axis.normalize()
    horn = pivot+V(0,0,-18)
    link = horn-pin

    def rotated(key, origin, ax, theta):
        shape = doc.getObject(key).Shape.copy()
        shape.rotate(origin,ax,theta)
        return shape

    minimum = {}
    moments = []
    for theta in range(41):  # +Y: el borde de fuga se mueve hacia abajo.
        h = pivot+App.Rotation(h_axis,theta).multVec(horn-pivot)
        lo,hi = 0.,75.
        for _ in range(45):
            angle = (lo+hi)/2
            p = center+App.Rotation(axis,angle).multVec(pin-center)
            if (h-p).Length > link.Length:
                hi = angle
            else:
                lo = angle
        assert abs((h-p).Length-link.Length) < 1.e-7, theta
        d = h-p
        d.normalize()
        # Signo constante y módulo separado de cero en ambas articulaciones.
        arms = (-axis.cross(p-center).dot(d),-h_axis.cross(h-pivot).dot(d))
        assert min(arms) > 10, (theta,arms)
        moments.append(arms)
        # El mismo movimiento rígido lleva ambos extremos de la biela a sus pasadores.
        swing = App.Rotation(link,h-p) if theta else App.Rotation()
        pl = App.Placement(p-swing.multVec(pin),swing)
        moving = {"brazo":rotated("FlapDBrazo",center,axis,angle)}
        for key in ("VarillaM2","HorquillaServo","HorquillaHorn"):
            shape = doc.getObject("FlapD"+key).Shape.copy()
            shape.Placement = pl.multiply(shape.Placement)
            moving[key] = shape
        flap = rotated("FlapD",pivot,h_axis,theta)
        horn_shape = rotated("FlapDHorn",pivot,h_axis,theta)
        for label,shape in moving.items():
            fixed = ["FlapDTapa","FlapDMarco","PielInferiorD"]
            for key in fixed+["flap"]:
                target = flap if key=="flap" else doc.getObject(key).Shape
                distance = shape.distToShape(target)[0]
                name = label+"/"+key
                if name not in minimum or minimum[name][0]>distance:
                    minimum[name] = (distance,theta)
                assert distance > .2, (name,theta,distance)
        for key,target in (("brazo",moving["brazo"]),("horn",horn_shape)):
            dist = moving["VarillaM2"].distToShape(target)[0]
            assert dist > .2, ("varilla",key,theta,dist)
        for key in ("LargueroTraseroD","WC4CentroD","AleronD","PielInferiorD","PielSuperiorD"):
            target = doc.getObject(key).Shape
            dist = flap.distToShape(target)[0]
            name = "flap/"+key
            if name not in minimum or minimum[name][0]>dist:
                minimum[name] = (dist,theta)
        name = "horn/LargueroTraseroD"
        dist = horn_shape.distToShape(doc.getObject("LargueroTraseroD").Shape)[0]
        if name not in minimum or minimum[name][0]>dist:
            minimum[name] = (dist,theta)
    print(f"Flap 40° abajo: servo {angle:.3f}°; brazos efectivos mínimos "
          f"{min(a for a,b in moments):.2f}/{min(b for a,b in moments):.2f} mm.")
    for key,(dist,theta) in minimum.items():
        print(f"  {key}: {dist:.3f} mm a {theta}°")
    spar = doc.getObject("LargueroTraseroD").Shape
    overlap = flap.common(spar).Volume
    print(f"Volumen flap/larguero a 40°: {overlap:.3f} mm³.")
    blocked = {k:v for k,v in minimum.items() if v[0] <= .2}
    if overlap > 1.e-6 or blocked:
        raise ValueError(f"NO habilitar 40° con este bisel: {blocked}; "
                         f"solape flap/larguero a 40° {overlap:.3f} mm³")
    print("El barrido CAD queda libre con el bisel instalado.")


if __name__ == "__main__":
    doc = App.newDocument()
    m._wing.build(doc)
    m.build(doc)
    doc.recompute()
    verificar(doc)
