"""Estructura interior: alzado y vistas de frente a partir del FCStd guardado."""
import FreeCAD as App
from matplotlib.patches import Patch
from vista_frontal import HERE, fill, plt, projection


def generar(doc):
    fig = plt.figure(figsize=(15,7),layout="constrained")
    grid = fig.add_gridspec(2,9,height_ratios=(1.05,1))
    ax = fig.add_subplot(grid[0,:])
    partes = doc.FuselajeEmpenaje.Group
    colores = {"Costado":"#ede0c9","Guías y mandos":"#667681",
               "Montantes 3 × 5":"#3a825e","Cuadernas fijas":"#a96827",
               "Extremos de cabina":"#306c99","Cuadernas guía de cola":"#965653"}
    fijas = [doc.getObject("F"+str(i)) for i in range(1,6)]
    cabina = [doc.F6,doc.F7]
    cola = [doc.GuiaRadioMedia, doc.GuiaRadioTrasera]
    titulos = {"GuiaRadioMedia":"Cola · media", "GuiaRadioTrasera":"Cola · trasera"}
    grupos = ([doc.LateralI],
              [p for p in partes if p.Name.startswith("VarillaFus")] + [doc.GuiaRadioGas],
              [p for p in partes if p.Name.startswith("Montante")], fijas, cabina, cola)
    for objs,color in zip(grupos,colores.values()):
        fill(ax,projection(objs,(0,2)),color)
    for obj in fijas+cabina+cola:
        b = obj.Shape.BoundBox
        # F6 está inmediatamente delante de F2; F7, delante de F5.
        dx = {"F6":-18,"F7":-19,"F3":-13,"F5":10,"F2":12}.get(obj.Name,0)
        ax.annotate(titulos.get(obj.Name,obj.Name),(b.Center.x,b.ZMax),xytext=(dx,8),textcoords="offset points",
                    ha="center",size=9,arrowprops=dict(arrowstyle="-",color="#38444a"))
    ax.set(aspect="equal",xlabel="Alzado · X (mm), desde la trompa hacia la cola",ylabel="Z (mm)")
    ax.margins(x=.02,y=.22)
    ax.legend(handles=[Patch(color=c,label=n) for n,c in colores.items()],
              loc="lower right",ncol=3,fontsize=8)
    frentes = [(obj,color) for grupo,color in zip(grupos[3:], list(colores.values())[3:])
               for obj in grupo]
    for i,(obj,color) in enumerate(frentes):
        ax = fig.add_subplot(grid[1,i])
        fill(ax,projection([obj]),color)
        ax.set(aspect="equal",title=titulos.get(obj.Name,obj.Name),xlim=(-40,40))
        ax.tick_params(labelsize=7)
        ax.set_xlabel("Y (mm)")
    fig.suptitle("Curare 40  |  Cuadernas y montantes del fuselaje",fontsize=18)
    fig.savefig(HERE/"cuadernas_fuselaje.png",dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    doc = App.openDocument(str(HERE/"Curare_40.FCStd"))
    generar(doc)
    App.closeDocument(doc.Name)
