import os, sys; sys.path.insert(0, os.environ.get("EXCALIDRAW_TOOLS", "/workspace/tig-tools"))
from excalidraw_gen import Diagram
# (a) pipeline
d=Diagram()
d.text("Prompt-layout re-test setup: same model, two prompt layouts, 14 conditions per item",0,-70,size=26)
a=d.box("600 fresh AG News\ntest items\n(150 per class)",0,0,color="blue")
b=d.box("6 demo draws\n(4 shots, 1 per class)\nseeds 12550-12555",0,200,color="blue")
c=d.box("Layout B\noriginal run's layout\n(biased)",420,0,color="red")
e=d.box("Layout D\ncorrected\n(article first)",420,200,color="green")
f=d.box("Qwen3-0.6B\nCPU fp32, logits only\n0-shot + 4-shot x 6 draws",840,100,color="yellow")
g=d.box("8,400 predictions\n= 600 x 14 conditions",1250,100,color="gray")
h=d.box("Two-way bootstrap\n10,000 reps\nH1 / H2 / verdict",1250,320,color="violet")
d.arrow(a,c); d.arrow(a,e); d.arrow(b,c); d.arrow(b,e)
d.arrow(c,f); d.arrow(e,f); d.arrow(f,g); d.arrow(g,h)
d.export_png("results/diagrams/diagram_pipeline.png")
# (b) layouts
d=Diagram(font_size=16)
d.text("The two prompt layouts (one 4-shot example shown)",0,-70,size=26)
d.compare("B: options before article, bare letter",
 ["user: 'Classify the news article. A = World; B = Sports; C = Business; D = Science and Technology. Reply with only the label letter.'",
  "then demos as text:\nArticle: ...  Label: X",
  "then: Article: <test>  Label:",
  "score bare A / B / C / D at the first answer token"],
 "D: article first, answer prefilled",
 ["demos as chat turns:\nuser: Article: ... Which topic is this article about? A. World B. Sports C. Business D. Science/Technology. Answer with just the letter.",
  "assistant: 'The answer is X'",
  "final user turn: same format with test article",
  "assistant prefill 'The answer is', score ' A' / ' B' / ' C' / ' D'"],
 color_a="red",color_b="green")
d.export_png("results/diagrams/diagram_layouts.png")
