import os, sys
import pymupdf
VER = sys.argv[1] if len(sys.argv) > 1 else "v1"
S3 = r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-工作事故调查测量审计"
OUT = os.path.join(S3, f"gate_a_pages_{VER}")
os.makedirs(OUT, exist_ok=True)
for label, pdf in [("Manuscript", f"GateA_proof_Manuscript_en_{VER}_AWEH.pdf"),
                   ("Appendix", f"GateA_proof_Appendix_en_{VER}_AWEH.pdf")]:
    d = pymupdf.open(os.path.join(S3, pdf))
    for i, pg in enumerate(d, 1):
        pix = pg.get_pixmap(dpi=110)
        pix.save(os.path.join(OUT, f"{label}_page_{i:02d}.png"))
    print(label, len(d), "pages")
    d.close()
