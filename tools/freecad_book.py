"""Run with FreeCADCmd from the directory containing E01.svg through F01.svg."""
from pathlib import Path
import FreeCAD as App
import TechDraw

directory=Path.cwd()
name='TowerLight_A3.FCStd'
codes=['E01','E02','E03','F01']
fields={'Project','SheetTitle','Controller','Station','SheetCode'}
def verify(doc):
    pages=[x for x in doc.Objects if x.isDerivedFrom('TechDraw::DrawPage')]
    assert len(pages)==4
    for page,code in zip(pages,codes):
        obj=page.Template
        assert page.Label.startswith(code)
        assert obj.isValid() and page.isValid()
        assert set(obj.EditableTexts.keys())==fields, (code,obj.EditableTexts)
        assert obj.EditableTexts['SheetCode'].startswith(code)
        assert abs(float(obj.Width)-420)<.001 and abs(float(obj.Height)-297)<.001
        print('VERIFY',code,round(float(obj.Width)),round(float(obj.Height)),len(obj.EditableTexts),obj.EditableTexts['SheetTitle'],flush=True)

def run():
    path=directory/name
    if not path.exists():
        doc=App.newDocument('TowerLight_A3')
        doc.Label='天塔之光 A3 图册'
        doc.CreatedBy='miluu2333'
        doc.Company=''
        if hasattr(doc,'LastModifiedBy'):
            doc.LastModifiedBy='miluu2333'
        for code in codes:
            template=code+'.svg'
            assert (directory/template).is_file()
            page=doc.addObject('TechDraw::DrawPage','Sheet_'+code)
            drawing=doc.addObject('TechDraw::DrawSVGTemplate','Artwork_'+code)
            drawing.Template=template
            page.Template=drawing
            doc.recompute()
            assert set(drawing.EditableTexts.keys())==fields,(drawing.EditableTexts,drawing.Template)
            page.Label=code+'  '+drawing.EditableTexts['SheetTitle']
            drawing.Label=code+'  标题栏'
        doc.recompute()
        verify(doc)
        doc.saveAs(str(path))
        App.closeDocument(doc.Name)
    doc=App.openDocument(str(path))
    doc.recompute()
    verify(doc)
    App.closeDocument(doc.Name)
    print('CAD_BOOK_VERIFIED',path.stat().st_size,flush=True)
run()

