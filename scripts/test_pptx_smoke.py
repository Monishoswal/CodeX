from pptx import Presentation
from pptx.util import Inches

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_slide_layout = prs.slide_layouts[6] # blank
slide = prs.slides.add_slide(blank_slide_layout)

slide.notes_slide.notes_text_frame.text = "Test speaker note"
print("Slide created successfully, width:", prs.slide_width, "height:", prs.slide_height)
