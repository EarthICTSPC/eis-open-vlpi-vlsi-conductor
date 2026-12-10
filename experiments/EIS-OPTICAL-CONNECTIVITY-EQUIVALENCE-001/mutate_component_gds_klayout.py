"""Create controlled physical-port defects in a GDS component cell."""
from pathlib import Path
import pya

source=Path(input).resolve()
destination=Path(output).resolve()
kind=str(mutation)
layout=pya.Layout()
layout.read(str(source))
cell=layout.cell("splitter")
if cell is None:
    raise RuntimeError("splitter cell not found in GDS")
if kind=="delete_marker":
    layer=layout.find_layer(101,0)
    shapes=cell.shapes(layer)
    candidates=list(shapes.each())
    if not candidates:
        raise RuntimeError("no splitter marker polygon available to mutate")
    shapes.erase(candidates[0])
elif kind=="delete_port_label":
    layer=layout.find_layer(102,0)
    shapes=cell.shapes(layer)
    target=None
    for shape in shapes.each():
        if shape.is_text() and shape.text.string=="PORT:arm_1":
            target=shape
            break
    if target is None:
        raise RuntimeError("splitter PORT:arm_1 label not found")
    shapes.erase(target)
else:
    raise RuntimeError("unsupported mutation: "+kind)
destination.parent.mkdir(parents=True,exist_ok=True)
layout.write(str(destination))
print("MUTATED_GDS_WRITTEN: "+kind)
