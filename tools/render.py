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
