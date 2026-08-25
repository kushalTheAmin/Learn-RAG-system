import sys, os, fitz, re
sys.path.insert(0,"/private/tmp/claude-501/-Users-kushal-Desktop-Personal-New-Model-Project/9c53779b-900b-4423-9784-6ac980db1285/scratchpad")
import extract
BASE="/Users/kushal/Desktop/Satsang/Books/"
OUT="/Users/kushal/Desktop/Satsang/_converted/"
os.makedirs(OUT, exist_ok=True)
BOOKS=["Swamini_Vato_36.pdf","Aksharbrahman_Gunatitanand_Swami_Part_1.pdf",
 "Brahmswarup_Yogiji_Maharaj_Sanxispt_Jivancharitra_Sampurn.pdf","SAHRADAYI.pdf",
 "4.MANAN CHINTAN.pdf","Bhede Sakshi Anant na 2.pdf","Bhede Sakshi Anant na 3.pdf",
 "10-10-1993-Swamiji-Gosti.pdf","ચિનમય ધોધ...pdf",
 "GhanshyamCharitra-eng.pdf","KishoreSatsangPravesh-eng.pdf",
 "../SahajanandCharitra-eng.pdf"]
tot=0
for b in BOOKS:
    d=fitz.open(BASE+b)
    pages=[]
    for i in range(len(d)):
        t=extract.page_text(d[i])
        pages.append(f"\n\n===== [{b}] page {i+1} =====\n{t}")
    txt="".join(pages)
    fn=os.path.splitext(b)[0]+".txt"
    open(OUT+fn,"w").write(txt)
    words=len([w for w in txt.split() if re.search('[઀-૿]',w)])
    tot+=words
    print(f"  {b[:44]:<46}{len(d):>4}p  {words:>8,} Gujarati words -> {fn}")
print(f"\nTOTAL: {tot:,} Gujarati words across {len(BOOKS)} books")
