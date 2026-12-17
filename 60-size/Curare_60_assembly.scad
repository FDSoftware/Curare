// Curare 60 Hybrid · mm · F5. Mantener mallas/, motor/ y tren/soporte/ junto al archivo.
vista = "avion"; // [avion, fuselaje, centro, union, larga, vainas, fijacion, tetones, cabina, cola, talon, encastre_F4, proa, servicio, motor, bancada, suelo, soporte]
mostrar_motor = true;
mostrar_escape = true;
mostrar_cono = true;
mostrar_equipo = true;
mostrar_cubierta = true;
mostrar_dorso = true;
// En encastre_F4: levantar el asiento y la deriva para ver la ranura.
levantar_deriva = 0; // [0:1:35]
mostrar_varillas_F4 = true;
mostrar_costados = true;
mostrar_ejes = false;
// Capó: servicio retira la mitad derecha; proa permite desplazarla.
extraer_tapa = 0; // [0:1:95]
mostrar_accesos = true;
// En «fijacion»: bajar los dos M4 y sus arandelas (mm).
extraer_M4 = 0; // [0:1:35]
mostrar_vainas = true;
mostrar_refuerzos_ala = true;
// En «union»: desplazar cada panel en Y y levantar el puente de retención.
separacion = 0; // [0:1:380]

/* [Suelo - estudio de despeje] */
// Seleccionada 12×7. El paso no modifica el radio del disco.
diametro_helice = 12; // [11,12,13]
referencia_tren = "adaptado"; // [adaptado, bridas, alzado]
// «adaptado»: nariz 105 mm y principales cortas.
principal_corta = 102; // [100,102]
// Fotos: de la brida al eje. Comparar 138 con 100 o 102.
brida_principal_mm = 138; // [100:1:138]
brida_nariz_mm = 145; // [130:1:150]
// Sólo para «alzado»: del pivote al eje.
principal_mm = 110; // [105:1:115]
compresion_nariz = 0; // [0:1:20]
compresion_principales = 0; // [0:1:20]

/* [Soporte de nariz y tanque] */
// En soporte, avión y fuselaje: 0 recogido, 90 desplegado.
giro_nariz = 0; // [0:1:90]
// En soporte, ocultar la rueda para inspeccionar el pasador y la horquilla.
mostrar_rueda_nariz = true;

/* [Hidden] */
include <mallas/piezas.scad>
include <tren/soporte/piezas.scad>
include <motor/accesos.scad>

servicio = vista == "servicio";
proa = vista == "proa" || servicio;
detalle = proa || vista == "motor";
bancada = vista == "bancada";
suelo = vista == "suelo";
soporte = vista == "soporte";
adaptado = suelo && referencia_tren == "adaptado";
junta = vista == "union";
f8 = vista == "fijacion";
frente = vista == "tetones";
larga = vista == "larga";
f4 = vista == "encastre_F4";
$vpt = f4 ? [671,0,93+levantar_deriva/2] : proa ? [-253,16+extraer_tapa/2,46] : soporte ? [-91,0,46-54*sin(giro_nariz)] : suelo ? [-90,0,180] : bancada ? [-240,0,54] : larga ? [135,0,0] : f8 ? [266,0,2-extraer_M4/2] : frente ? [12,0,2] : vista == "vainas" ? [141, 172, 1] : detalle ? [-236, 10, 35] : vista == "centro" || junta ? [135, 0, 10] :
    vista == "talon" ? [934,0,53] : vista == "cabina" ? [-104, 0, 108] : vista == "cola" ? [856, 0, 100] : [270, 0, 52];
$vpd = f4 ? 126+levantar_deriva : proa ? 475+extraer_tapa*1.2 : soporte ? 510+245*sin(giro_nariz) : suelo ? 1130 : bancada ? 250 : larga ? 1410 : f8 ? 202+extraer_M4 : frente ? 235 : vista == "vainas" ? 890 : detalle ? 640 : junta ? 1300+separacion*3.4 : vista == "centro" ? 1540 :
    vista == "talon" ? 370 : vista == "cabina" ? 545 : vista == "cola" ? 980 : vista == "fuselaje" ? 2600 : 3120;
$vpr = f4 ? [67,0,223] : proa ? [69,0,204] : soporte ? [101,0,338] : suelo ? [90,0,0] : bancada ? [63,0,225] : larga ? [35,0,100] : f8 ? [111,0,66] : frente ? [60,0,218] : vista == "vainas" ? [62,0,30] : junta ? [44, 0, 102] : vista == "cola" || vista == "cabina" ? [90, 0, 180] :
    vista == "talon" ? [90,0,0] : detalle ? [76, 0, 158] : [57, 0, 149];

function en(x, lista) = len([for (a = lista) if (x == a) 1]) > 0;
function costilla_union(n) = en(n,["W3I","W3D","W4I","W4D","W5I","W5D","W6I","W6D","W7I","W7D"]);
function pieza_union(g,n) = costilla_union(n) ||
    en(g,["Carbono","Retencion","Guias","Raices","Vainas","RefuerzosAla","Adhesivo"]);
function visible(g, n) =
    vista=="talon" ? en(n, ["FondoCola","PosteCola","PatinCola","AsientoDeriva","Deriva","Timon"]) ||
                     (mostrar_costados && en(n, ["CostadoI","CostadoD"])) :
    f4 ? en(n, ["F4","AsientoDeriva","Deriva"]) || (mostrar_costados && n=="CostadoI") ||
         (mostrar_varillas_F4 && en(n, ["ApoyoAltoD","ApoyoAltoI","ApoyoBajoD","ApoyoBajoI"])) :
    n=="Dorso" && !mostrar_dorso ? false :
    en(n, ["AsientoDeriva","PosteCola","PatinCola"]) && vista=="fuselaje" ? true :
    soporte ? en(n,["F1a","F1b","F2a","F2b"]) :
    suelo && en(g,["Tren","TrenNariz","SoporteNariz","Deposito"]) ? false :
    (servicio || extraer_tapa>0) && en(n,["TornilloCapoD1","TornilloCapoD2",
        "TornilloCapoFrente1","TornilloCapoFrente2"]) ? false :
    servicio && n=="CapoServicio" ? false :
    bancada ? g == "Bancada" :
    f8 ? en(g,["ReceptorF8","HerrajesF8"]) || en(n,["LenguetaM4I","LenguetaM4D","W3I","W3D","SalidaI","SalidaD"]) :
    frente ? en(n,["SoporteTetonI","SoporteTetonD","TetonHayaI","TetonHayaD","F2a","F2b",
        "AtaqueI","AtaqueD","FalsoAtaqueI","FalsoAtaqueD","RaizI","RaizD","W3I","W3D"]) :
    en(g, ["Vainas","Adhesivo"]) && !mostrar_vainas ? false :
    en(g, ["RefuerzosAla","Adhesivo"]) && !mostrar_refuerzos_ala ? false :
    larga ? pieza_union(g,n) ||
        en(n,["LargueroSupD","LargueroSupI","LargueroInfD","LargueroInfI","PlacaTrenD","PlacaTrenI",
              "SoporteTetonI","SoporteTetonD","RuedaI","RuedaD","PataI","PataD","RetractilD","RetractilI",
              "DS843MGI","DS843MGD","DS239HVI","DS239HVD"]) :
    vista == "vainas" ? n[len(n)-1] == "D" && (en(g, ["Vainas","RefuerzosAla","Adhesivo"]) ||
        costilla_union(n) || en(n, ["Tope12D","Tope8D","GuiaDobleD"])) :
    junta ? pieza_union(g,n) || g == "FijacionAla" :
    vista == "cabina" && !en(g, ["Costados","Refuerzos","Cubierta","Cuadernas","Cabina",
        "Capo","HerrajesCapo","Motor","Bancada","Escape","Cono"]) ? false :
    vista == "cola" && !en(g, ["Costados","Cubierta","Cuadernas","Cola","Mandos","ListonesFuselaje"]) ? false :
    g == "Motor" ? mostrar_motor :
    g == "Escape" ? mostrar_escape :
    g == "Cono" ? mostrar_cono :
    g == "Bancada" ? true :
    vista == "motor" ? false :
    en(g,["Capo","HerrajesCapo"]) ? mostrar_cubierta :
    proa && !en(n, ["CostadoD","CostadoI","RefuerzoD","RefuerzoI",
        "F1a","F1b","RemateCabina","MarcoCabina","Cupula","FondoAbierto","TanqueAC350","TaponEstimado","CajaCanal"]) ? false :
    g=="SoporteNariz" ? true :
    g=="TrenNariz" ? mostrar_equipo :
    g == "Costados" ? mostrar_costados :
    en(g, ["Cubierta","Cabina"]) ? mostrar_cubierta :
    en(g, ["Servos","Radio","Tren","Deposito"]) ? mostrar_equipo &&
        (vista != "fuselaje" || en(n, ["Gas_CS238MG","Direccion_DS329MG","Profundidad_DS329MG"])
            || g == "Radio" || g == "Deposito") :
    vista == "fuselaje" ? en(g, ["Cuadernas","Refuerzos","ListonesFuselaje","ReceptorF8"]) || en(n,["TuercaM4I","TuercaM4D"]) : true;

function alfa(g) =
    (f8 || frente) && en(g,["SemialaI","SemialaD","ListonesI","ListonesD","Cuadernas","ReceptorF8"]) ? .32 :
    vista == "vainas" ? (g == "SemialaD" ? .23 : 1) :
    g == "Vainas" ? .38 :
    (junta || larga) && en(g, ["SemialaI","SemialaD"]) ? .4 :
    g == "Cabina" ? 0.48 :
    en(g, ["Costados","Cubierta"]) ? (detalle ? 0.58 : 0.85) :
    proa && en(g, ["Cuadernas","Refuerzos"]) ? 0.56 : 1;

module pieza(n) {
    import(str("mallas/", n, ".stl"), convexity=12);
}

module recorte(g) {
    if (f8 || frente)
        intersection() {
            children();
            if (f8) translate([225,-45,-19]) cube([70,90,45]);
            else translate([-32,-45,-18]) cube([94,90,40]);
        }
    else if ((proa && en(g, ["Costados","Refuerzos","Cubierta","Cabina","Deposito","SoporteNariz"])) || vista == "centro")
        intersection() {
            children();
            color([.6,.45,.28])
                if (proa) translate([-380,-100,-80]) cube([220,200,250]);
                else translate([-55,-400,-70]) cube([405,800,260]);
        }
    else children();
}

module conjunto() for (p = piezas) if (visible(p[0], p[1])) {
    if (f4)
        translate(en(p[1],["AsientoDeriva","Deriva"]) ? [0,0,levantar_deriva] : [0,0,0])
            color(p[2]/255) pieza(p[1]);
    else if (larga) {
        // Nivelar el ala y recortar los largueros sólo para esta vista.
        color(p[2]/255, alfa(p[0])) intersection() {
            rotate([0,-1,0]) pieza(p[1]);
            translate([-50,-400,-50]) cube([400,800,120]);
        }
    }
    else if (junta) {
        s = p[1][len(p[1])-1] == "D" ? 1 : -1;
        altura = separacion == 0 ? 0 : min(55,15+separacion);
        paso = p[0] == "Carbono" ? [0,0,0] :
               p[0] == "Retencion" ? altura*[sin(1),0,cos(1)] : [0,s*separacion,0];
        translate(paso) color(p[2]/255, alfa(p[0])) pieza(p[1]);
    }
    else if (p[1]=="CapoServicio")
        recorte(p[0]) translate([0,extraer_tapa,0]) color(p[2]/255) pieza(p[1]);
    else if (p[0]=="TrenNariz")
        recorte(p[0]) translate(pivote_proa) rotate([0,giro_nariz,0]) translate(-pivote_proa)
            color(p[2]/255) pieza(p[1]);
    else if (f8 && en(p[1],["TornilloM4I","TornilloM4D","ArandelaM4I","ArandelaM4D"]))
        translate(-extraer_M4*[sin(1),0,cos(1)]) color(p[2]/255) pieza(p[1]);
    else if (vista == "centro" && en(p[0], ["Costados","Cubierta","Cabina"]))
        %recorte(p[0]) pieza(p[1]);
    else
        color(p[2]/255, alfa(p[0])) recorte(p[0]) pieza(p[1]);
}

module soporte_bajo(angulo, compresion=0) {
    module malla(n) import(str("tren/soporte/",n,".stl"),convexity=10);
    for (p=proa_baja) if (!soporte || mostrar_rueda_nariz || p[1]!="RuedaDos")
        color(soporte && p[1]=="EjeProa" ? [1,.45,.06] : p[2]/255,
              soporte && p[1]=="FondoAbierto" ? .45 : 1)
        if (p[0]!="Movil") malla(p[1]);
        else translate(pivote_proa) rotate([0,angulo,0]) {
            // Recortar sólo la longitud libre de la pata en el ensayo de compresión.
            if (p[1]=="PataCorta")
                scale([1-compresion/vastago_proa,1,1]) translate(-pivote_proa) malla(p[1]);
            else translate(-pivote_proa-[compresion,0,0]) malla(p[1]);
        }
}

// Hipótesis de tren/despeje.py. Ejes de rueda horizontales.
module en_pista() {
    radio = diametro_helice*12.7;
    rm = 2.25*12.7;
    rn = 25.4;
    foto = referencia_tren == "bridas" || adaptado;
    nariz = (adaptado ? eje_proa : [-188.08,0,foto ? 19.53-brida_nariz_mm : -117.86])+[0,0,compresion_nariz];
    // Cara inferior de PlacaTrenD y sus direcciones en coordenadas del montaje.
    brida = [123.36536,258.20884,-8.79115];
    normal = [.02553743,.04780202,-.99853032];
    lateral = [.00083503,.99885474,.04783891];
    pivote = foto ? brida-8*normal : [123.64295,257.45069,7.11164];
    fin = foto ? brida+((adaptado ? principal_corta : brida_principal_mm)-compresion_principales)*normal :
        pivote-(principal_mm-compresion_principales)*[.01743261,-.04761294,.99871374];
    principal = foto ? fin-20*lateral : fin;
    d = principal-nariz;
    ang = atan2(d.z,d.x)-asin((rm-rn)/norm([d.x,d.z]));
    vertical = [-sin(ang),0,cos(ang)];
    piso = nariz*vertical-rn;
    plato = [-313.84,0,50.87];
    eje = [cos(3)*cos(2),-cos(3)*sin(2),sin(3)];
    axial = vertical*eje;
    libre = plato*vertical-piso-radio*sqrt(1-axial*axial);
    punta = plato-radio*(vertical-axial*eje)/sqrt(1-axial*axial);
    echo(despeje_mm=libre, morro_arriba_grados=ang);
    module pata(a,b,r,centro) {
        color("silver") hull() for (p=[a,b]) translate(p) sphere(r=5,$fn=20);
        if (foto && norm(centro-b)>0)
            color("silver") hull() for (p=[b,centro]) translate(p) sphere(r=2.5,$fn=16);
        translate(centro) rotate([90,0,0]) {
            color("#303744") cylinder(r=r,h=16,center=true,$fn=96);
            color("silver") cylinder(r=r*.46,h=17,center=true,$fn=48);
        }
    }
    translate([0,0,-piso]) rotate([0,ang,0]) {
        conjunto();
        if (adaptado) soporte_bajo(90,compresion_nariz);
        else pata([-188.08,0,foto ? 27.53 : 7.07],nariz,rn,nariz);
        for (s=[-1,1]) scale([1,s,1]) pata(pivote,fin,rm,principal);
        color("#147ca0",.65) translate(plato) rotate([0,-3,-2])
            rotate([0,90,0]) cylinder(r=radio,h=1,center=true,$fn=180);
    }
    color("#656d73") translate([-470,-350,-4]) cube([1600,700,4]);
    color(libre>0 ? "#00795f" : "red") translate([punta*[cos(ang),0,sin(ang)],-50,0]) {
        translate([0,0,min(0,libre)]) cylinder(r=1.3,h=abs(libre));
        for (z=[0,libre]) translate([-10,0,z-0.6]) cube([20,2,1.2]);
        translate([-14,0,max(9,libre/2)]) rotate([90,0,0])
            linear_extrude(1) text(str(round(libre*10)/10," mm"),size=10,halign="right",valign="center");
    }
}

if (suelo) en_pista(); else conjunto();
if (soporte) soporte_bajo(giro_nariz);
if (servicio && mostrar_accesos)
    for (a=accesos) let(v=a[1]-a[0]) color(a[2]>3 ? "#00bb86" : "#ffa300")
        translate(a[0]) rotate(a=acos(v.z/norm(v)),v=cross([0,0,1],v))
            cylinder(h=norm(v),r=a[2],$fn=32);

if (mostrar_ejes && en(vista, ["avion","centro","fuselaje"]))
    color("deepskyblue") rotate([0,1,0]) {
        // Diámetros sólo gráficos.
        for (s = [-1,1]) translate([-30, s*18.25, 0.655]) rotate([0,90,0]) cylinder(r=1, h=105, $fn=16);
        for (s = [-1,1]) translate([275.3822,s*12,-18]) cylinder(r=1, h=48, $fn=16);
    }
