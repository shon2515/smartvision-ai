from io import BytesIO
from collections import Counter
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor


def report(a,rows,focus,image,minimum):
    buf=BytesIO()
    pdf=Canvas(buf,pagesize=(595,842))
    pdf.setTitle("SmartVision AI | Vehicle track review")
    def text(x,y,value,n=11,b=False,color="#122b43"):
        pdf.setFillColor(HexColor(color))
        pdf.setFont("Helvetica-Bold" if b else "Helvetica",n)
        pdf.drawString(x,y,str(value))
    def head(title):
        pdf.setFillColor(HexColor("#102d48"))
        pdf.rect(0,736,595,106,fill=1,stroke=0)
        text(38,806,"SMARTVISION    /    HYBRID V3",10,True,"#6ee4c7")
        text(38,765,title,23,True,"#ffffff")
        text(38,28,a["bank"],9)
        text(500,28,"Page "+str(pdf.getPageNumber()),9)
    head("Vehicle analysis")
    text(38,701,f"{a['model']}   /   ByteTrack   /   {a['n']} frames   /   {a['fps']:.2f} FPS   /   {a['device']}"[:88])
    text(38,676,f"Input {a['size']} px    |    Confidence threshold {a['conf']:.2f}    |    Minimum observations {minimum}")
    text(38,634,f"{len(rows)} retained tracks",19,True)
    counts=Counter(r["label"] for r in rows)
    text(38,608,"     ".join(f"{k.title()}  {counts[k]}" for k in ["car","truck","bus","motorcycle"]),12)
    if focus:
        text(38,557,f"Track {focus['track']}   /   {focus['label'].title()}   /   Review frame {focus['review']}",15,True)
        text(38,532,f"Frames {focus['first']} to {focus['last']}   |   Observations {focus['observations']}   |   Review confidence {focus['confidence']:.1%}")
        pdf.drawImage(ImageReader(BytesIO(image)),38,162,518,350,preserveAspectRatio=True,anchor="c")
    else:
        text(38,500,"No evidence frame selected. See the retained track count above.")
    text(38,120,"Interpretation",12,True)
    text(38,99,"Counts describe predicted tracks in the processed segment. A vehicle can receive several IDs.",10)
    text(38,81,"Verify the highlighted detection before using this report. Frame numbering starts at one.",10)
    if a["short"]:
        text(38,60,"The source ended earlier than expected. Results are partial.",10,True)
    pdf.showPage()
    for start in range(0,len(rows),26):
        head("Track register")
        for i,r in enumerate([None]+rows[start:start+26]):
            vals=["ID","Class","First","Last","Seen","Review","Score"] if not r else [
                r["track"],r["label"],r["first"],r["last"],r["observations"],r["review"],f"{r['confidence']:.1%}"]
            for x,v in zip([38,96,201,266,330,405,497],vals):
                text(x,700-i*24,v,10,i==0,"#087e73" if i==0 else "#122b43")
        pdf.showPage()
    pdf.save()
    return buf.getvalue()
