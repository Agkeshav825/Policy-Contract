"""Download three public documents and save them as PDFs."""
import re, requests
from fpdf import FPDF
B="https://raw.githubusercontent.com/"
DOCS={"Employee_Handbook_37signals.pdf":"basecamp/handbook/master/benefits-and-perks.md",
"Apache_License_2.0.pdf":"apache/kafka/trunk/LICENSE",
"GitHub_Privacy_Statement.pdf":"github/docs/main/content/site-policy/privacy-policies/github-general-privacy-statement.md"}
for name,path in DOCS.items():
    r=requests.get(B+path,timeout=30); r.raise_for_status()
    text=re.sub(r"\[([^\]]+)\]\([^)]+\)",r"\1",r.text)
    text=text.encode("cp1252","replace").decode("cp1252")
    pdf=FPDF(); pdf.core_fonts_encoding="cp1252"; pdf.add_page(); pdf.set_font("Helvetica",size=11)
    pdf.multi_cell(0,5.5,text); pdf.output("documents/"+name); print("Saved",name)
