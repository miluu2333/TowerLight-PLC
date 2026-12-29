from base import tmp,cad,plc,root
import pymupdf
from shutil import copyfile

def render(path, stem, size, pages):
    with pymupdf.open(path) as doc:
        assert len(doc) == pages
        for i, pg in enumerate(doc, 1):
            name = stem + (str(i) if pages > 1 else '') + '.png'
            pg.get_pixmap(matrix=pymupdf.Matrix(size, size), alpha=False).save(tmp/name)

render(cad/'电气接线与控制流程_A3.pdf','a3_',1.65,4)
render(plc/'完整梯形图_23个网络.pdf','net',2.7,5)
for plot in ['system','scan']:
    render(tmp/(plot+'.pdf'),plot,3.5,1)
copyfile(root/'04 组态王'/'画面布局_待绑定.png',tmp/'panel.png')

# The two figures come from the exported V13 print pages, not schematic redrawings.
with pymupdf.open(root/'03 博途程序'/'V13程序块与变量表_博途打印选页.pdf') as native:
    assert len(native) == 6
    assert all(x in native[0].get_text() for x in ('Main [OB1]', 'FB_Tower', 'DB_Tower'))
    assert 'TowerLight [19]' in native[4].get_text()
    for index, box, name in [(0,(60,329,596,459),'ob1'),(4,(58,82,766,496),'tags')]:
        native[index].get_pixmap(matrix=pymupdf.Matrix(3.5,3.5), clip=pymupdf.Rect(box), alpha=False).save(tmp/('tia_'+name+'.png'))
