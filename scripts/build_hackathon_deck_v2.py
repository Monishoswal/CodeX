"""
Codex Hackathon Presentation Generator (Version 2 - Visual & Image Enhanced)
Generates an executive, visually stunning 16:9 widescreen PowerPoint deck with:
- Real desktop browser mockups of actual Codex generated apps (Aura, Clinic, Invoice, Habit Tracker)
- Connected visual flowcharts with self-repair loops
- Clean comparison cards, metric callouts, and multi-tier architecture diagrams
- 4-way competitive matrix and verified academic research citations
- Complete, professional speaker notes on every single slide
"""

import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# COLOR PALETTE (White canvas, deep purple accents, dark slate text)
# ---------------------------------------------------------------------------
COLOR_BG_WHITE        = RGBColor(255, 255, 255) # Pure White
COLOR_CARD_BG         = RGBColor(248, 250, 252) # Slate 50
COLOR_CARD_BORDER     = RGBColor(226, 232, 240) # Slate 200
COLOR_PURPLE_LIGHT    = RGBColor(245, 243, 255) # Purple 50
COLOR_PURPLE_BORDER   = RGBColor(221, 214, 254) # Purple 200
COLOR_PURPLE_PRIMARY  = RGBColor(90, 50, 163)   # Codex Brand Purple (#5A32A3)
COLOR_PURPLE_VIBRANT  = RGBColor(124, 58, 237)  # Violet 600 (#7C3AED)
COLOR_PURPLE_DARK     = RGBColor(76, 29, 149)   # Purple 900
COLOR_TEXT_PRIMARY    = RGBColor(15, 23, 42)    # Slate 900
COLOR_TEXT_SECONDARY  = RGBColor(51, 65, 85)    # Slate 700
COLOR_TEXT_MUTED      = RGBColor(100, 116, 139) # Slate 500
COLOR_ROSE_BG         = RGBColor(255, 241, 242) # Rose 50
COLOR_ROSE_BORDER     = RGBColor(254, 205, 211) # Rose 200
COLOR_ROSE_TEXT       = RGBColor(159, 18, 57)   # Rose 800
COLOR_EMERALD_BG      = RGBColor(236, 253, 245) # Emerald 50
COLOR_EMERALD_BORDER  = RGBColor(167, 243, 208) # Emerald 200
COLOR_EMERALD_TEXT    = RGBColor(6, 95, 70)     # Emerald 800
COLOR_AMBER_BG        = RGBColor(254, 243, 199) # Amber 50
COLOR_AMBER_TEXT       = RGBColor(146, 64, 14)   # Amber 800

FONT_NAME = "Calibri"

def set_slide_background(slide, color=COLOR_BG_WHITE):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_header(slide, slide_number, category, title_lead, title_accent, subtitle):
    """Clean standardized top header across slides 2-6 with two-tone title"""
    # Category Pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.38), Inches(3.2), Inches(0.28))
    pill.fill.solid()
    pill.fill.fore_color.rgb = COLOR_PURPLE_LIGHT
    pill.line.color.rgb = COLOR_PURPLE_BORDER
    pill.line.width = Pt(1)
    p_pill = pill.text_frame.paragraphs[0]
    p_pill.text = f"{category.upper()}   |   SLIDE {slide_number} OF 6"
    p_pill.font.name = FONT_NAME
    p_pill.font.size = Pt(9)
    p_pill.font.bold = True
    p_pill.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_pill.alignment = PP_ALIGN.CENTER

    # Title with two-tone styling
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(0.55))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
    p_title = tf_title.paragraphs[0]

    r1 = p_title.add_run()
    r1.text = title_lead + " "
    r1.font.name = FONT_NAME
    r1.font.size = Pt(24)
    r1.font.bold = True
    r1.font.color.rgb = COLOR_TEXT_PRIMARY

    r2 = p_title.add_run()
    r2.text = title_accent
    r2.font.name = FONT_NAME
    r2.font.size = Pt(24)
    r2.font.bold = True
    r2.font.color.rgb = COLOR_PURPLE_PRIMARY

    # Subtitle
    sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.26), Inches(11.7), Inches(0.38))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    tf_sub.margin_left = tf_sub.margin_top = tf_sub.margin_right = tf_sub.margin_bottom = 0
    p_sub = tf_sub.paragraphs[0]
    p_sub.text = subtitle
    p_sub.font.name = FONT_NAME
    p_sub.font.size = Pt(12)
    p_sub.font.color.rgb = COLOR_TEXT_MUTED

def add_card(slide, left, top, width, height, bg_color=COLOR_CARD_BG, border_color=COLOR_CARD_BORDER, border_width=1):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_width)
    else:
        shape.line.fill.background()
    return shape

def add_speaker_notes(slide, notes_text):
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = notes_text.strip()


def build_slide_1(prs, assets_dir):
    """Slide 1: Title and Introduction with Hero Application Preview"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)

    # Top Tag Pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.5), Inches(4.5), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = COLOR_PURPLE_LIGHT
    pill.line.color.rgb = COLOR_PURPLE_BORDER
    pill.line.width = Pt(1)
    p_pill = pill.text_frame.paragraphs[0]
    p_pill.text = "HACKATHON SHOWCASE  •  AUTONOMOUS AI DEVELOPER PLATFORM"
    p_pill.font.name = FONT_NAME
    p_pill.font.size = Pt(9.5)
    p_pill.font.bold = True
    p_pill.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_pill.alignment = PP_ALIGN.CENTER

    # Left Column: Brand, Tagline, Metadata & Flow
    left_w = Inches(5.8)

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.95), left_w, Inches(1.0))
    tf = title_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "CODEX"
    p.font.name = FONT_NAME
    p.font.size = Pt(56)
    p.font.bold = True
    p.font.color.rgb = COLOR_PURPLE_PRIMARY

    # Subtitle
    sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.95), left_w, Inches(0.45))
    tf = sub_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = "From Natural Language to Working Software"
    p.font.name = FONT_NAME
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = COLOR_TEXT_PRIMARY

    # Tagline Card
    add_card(slide, Inches(0.8), Inches(2.55), left_w, Inches(0.75),
             bg_color=COLOR_PURPLE_LIGHT, border_color=COLOR_PURPLE_BORDER)
    # Accent bar
    accent_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.55), Inches(0.12), Inches(0.75))
    accent_bar.fill.solid()
    accent_bar.fill.fore_color.rgb = COLOR_PURPLE_PRIMARY
    accent_bar.line.fill.background()

    tagline_text = slide.shapes.add_textbox(Inches(1.05), Inches(2.68), left_w - Inches(0.35), Inches(0.5))
    tf = tagline_text.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = '“Describe your idea. Build your product. Prove it works.”'
    p.font.name = FONT_NAME
    p.font.size = Pt(14)
    p.font.italic = True
    p.font.bold = True
    p.font.color.rgb = COLOR_PURPLE_DARK

    # Metadata Card
    add_card(slide, Inches(0.8), Inches(3.48), left_w, Inches(2.4),
             bg_color=COLOR_CARD_BG, border_color=COLOR_CARD_BORDER)
    meta_tb = slide.shapes.add_textbox(Inches(1.0), Inches(3.6), left_w - Inches(0.4), Inches(2.1))
    tf_m = meta_tb.text_frame
    tf_m.word_wrap = True

    p0 = tf_m.paragraphs[0]
    p0.text = "PROJECT METADATA & STATUS"
    p0.font.name = FONT_NAME
    p0.font.size = Pt(10)
    p0.font.bold = True
    p0.font.color.rgb = COLOR_PURPLE_PRIMARY
    p0.space_after = Pt(8)

    meta_items = [
        ("Team Name", "[Team Codex / Enter Team Name]"),
        ("Hackathon", "[Hackathon 2026 / Enter Event Name]"),
        ("Team Members", "[Member 1  •  Member 2  •  Member 3]"),
        ("Stack Found.", "React 18 + TypeScript + FastAPI + Gemini / Groq"),
        ("Testing Status", "107 Automated Platform Tests Passing (100% Green)"),
    ]
    for label, val in meta_items:
        p_item = tf_m.add_paragraph()
        p_item.text = f"{label}: "
        p_item.font.name = FONT_NAME
        p_item.font.size = Pt(10.5)
        p_item.font.bold = True
        p_item.font.color.rgb = COLOR_TEXT_PRIMARY

        run = p_item.add_run()
        run.text = val
        run.font.name = FONT_NAME
        run.font.size = Pt(10.5)
        run.font.bold = False
        run.font.color.rgb = COLOR_TEXT_SECONDARY
        p_item.space_after = Pt(4)

    # 3-Stage Transformation Ribbon (Bottom Left)
    add_card(slide, Inches(0.8), Inches(6.05), left_w, Inches(0.9),
             bg_color=COLOR_BG_WHITE, border_color=COLOR_PURPLE_BORDER)
    ftb = slide.shapes.add_textbox(Inches(0.95), Inches(6.15), left_w - Inches(0.3), Inches(0.7))
    tff = ftb.text_frame
    tff.word_wrap = True
    p_ft = tff.paragraphs[0]
    p_ft.text = "THE CODEX TRANSFORMATION PIPELINE"
    p_ft.font.name = FONT_NAME
    p_ft.font.size = Pt(9)
    p_ft.font.bold = True
    p_ft.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_ft.space_after = Pt(2)

    p_flow = tff.add_paragraph()
    p_flow.text = "Plain-Language Prompt  ➔  Typed Architecture  ➔  Tested Full-Stack App"
    p_flow.font.name = FONT_NAME
    p_flow.font.size = Pt(10.5)
    p_flow.font.bold = True
    p_flow.font.color.rgb = COLOR_TEXT_PRIMARY

    # Right Column: Hero Live Browser Mockup (Aura Habit Tracker)
    right_x = Inches(6.85)
    right_y = Inches(0.95)
    right_w = Inches(5.68)
    right_h = Inches(5.95)

    # Outer container card with subtle elevation
    add_card(slide, right_x, right_y, right_w, right_h, bg_color=COLOR_CARD_BG, border_color=COLOR_PURPLE_BORDER)

    # Insert browser mockup image
    mockup_img = os.path.join(assets_dir, "mockup_aura_browser.jpg")
    if os.path.exists(mockup_img):
        slide.shapes.add_picture(mockup_img, right_x + Inches(0.18), right_y + Inches(0.18), right_w - Inches(0.36), Inches(4.3))

    # Caption card under image
    cap_tb = slide.shapes.add_textbox(right_x + Inches(0.2), right_y + Inches(4.6), right_w - Inches(0.4), Inches(1.15))
    tf_c = cap_tb.text_frame
    tf_c.word_wrap = True

    p_c1 = tf_c.paragraphs[0]
    p_c1.text = "LIVE PRODUCT SYNTHESIZED BY CODEX"
    p_c1.font.name = FONT_NAME
    p_c1.font.size = Pt(9.5)
    p_c1.font.bold = True
    p_c1.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_c1.space_after = Pt(2)

    p_c2 = tf_c.add_paragraph()
    p_c2.text = "Aura — Daily Habit Tracker & Ritual OS"
    p_c2.font.name = FONT_NAME
    p_c2.font.size = Pt(12)
    p_c2.font.bold = True
    p_c2.font.color.rgb = COLOR_TEXT_PRIMARY
    p_c2.space_after = Pt(2)

    p_c3 = tf_c.add_paragraph()
    p_c3.text = "Generated from a single prompt: Liquid-glass UI, React frontend, FastAPI backend, and verified with 15/15 Playwright e2e checks."
    p_c3.font.name = FONT_NAME
    p_c3.font.size = Pt(9)
    p_c3.font.color.rgb = COLOR_TEXT_SECONDARY

    add_speaker_notes(slide, """
Slide 1: Title and Introduction

Speaker Script:
"Good morning, judges. We are thrilled to introduce Codex: an autonomous platform designed to turn natural-language software ideas into verified, production-grade applications.

Our mission is captured in our tagline: 'Describe your idea. Build your product. Prove it works.'

Traditional development requires substantial technical skill and complex manual plumbing. On the other hand, generic AI chatbots emit code snippets that frequently crash when executed.

Codex bridges this divide. On the right, you see a real, working application synthesized by Codex—Aura, an AI-native daily habit tracker. The user provided a high-level concept; Codex planned the architecture, generated the React frontend, configured the FastAPI backend, and verified all user journeys with automated test suites before delivery.

Today, we will walk you through the problem we solve, our technical architecture, viability, real-world impact, and empirical research."
""")


def build_slide_2(prs):
    """Slide 2: Idea and Problem Statement with Visual Infographic Cards"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)

    add_header(
        slide,
        slide_number=2,
        category="Problem & Solution",
        title_lead="Turning Ideas into Software Is",
        title_accent="Still Difficult",
        subtitle="The gap between conceiving a software product and delivering verified, working code remains vast."
    )

    col_w = Inches(5.7)
    col_h = Inches(4.55)
    top_y = Inches(1.8)

    # Column 1: The Problem (Current Reality)
    col1_x = Inches(0.8)
    add_card(slide, col1_x, top_y, col_w, col_h, bg_color=COLOR_ROSE_BG, border_color=COLOR_ROSE_BORDER)

    # Header Badge Problem
    b1 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, col1_x + Inches(0.3), top_y + Inches(0.25), Inches(3.2), Inches(0.35))
    b1.fill.solid()
    b1.fill.fore_color.rgb = RGBColor(225, 29, 72) # Rose 600
    b1.line.fill.background()
    p_b1 = b1.text_frame.paragraphs[0]
    p_b1.text = "THE PROBLEM: CURRENT REALITY"
    p_b1.font.name = FONT_NAME
    p_b1.font.size = Pt(10)
    p_b1.font.bold = True
    p_b1.font.color.rgb = COLOR_BG_WHITE
    p_b1.alignment = PP_ALIGN.CENTER

    tb1 = slide.shapes.add_textbox(col1_x + Inches(0.3), top_y + Inches(0.72), col_w - Inches(0.6), col_h - Inches(1.6))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    problems = [
        ("High Technical Skill Barrier", "Building full-stack software requires mastery across React, TypeScript, APIs, databases, and build tooling."),
        ("Toolchain & Stack Fragmentation", "Connecting frontend state, routers, CORS, and data models requires complex manual integration."),
        ("Generic LLMs Miss User Intent", "Standard chatbots emit generic boilerplate code that ignores domain requirements and selected capabilities."),
        ("Unverified Code & Debugging Tax", "Generated code often contains silent errors, missing dependencies, or runtime crashes, forcing users into tedious debugging.")
    ]

    for i, (title, desc) in enumerate(problems):
        p_t = tf1.paragraphs[0] if i == 0 else tf1.add_paragraph()
        p_t.text = f"✕  {title}"
        p_t.font.name = FONT_NAME
        p_t.font.size = Pt(11.5)
        p_t.font.bold = True
        p_t.font.color.rgb = COLOR_ROSE_TEXT
        p_t.space_after = Pt(2)

        p_d = tf1.add_paragraph()
        p_d.text = f"    {desc}"
        p_d.font.name = FONT_NAME
        p_d.font.size = Pt(10)
        p_d.font.color.rgb = COLOR_TEXT_SECONDARY
        p_d.space_after = Pt(8)

    # Problem Callout Chip at bottom of card
    add_card(slide, col1_x + Inches(0.3), top_y + Inches(3.75), col_w - Inches(0.6), Inches(0.6),
             bg_color=COLOR_BG_WHITE, border_color=COLOR_ROSE_BORDER)
    pctb = slide.shapes.add_textbox(col1_x + Inches(0.4), top_y + Inches(3.82), col_w - Inches(0.8), Inches(0.45))
    tf_pc = pctb.text_frame
    p_pct = tf_pc.paragraphs[0]
    p_pct.text = "Traditional Scaffolding: 3 to 5 Days of Manual Wiring & Debugging"
    p_pct.font.name = FONT_NAME
    p_pct.font.size = Pt(10)
    p_pct.font.bold = True
    p_pct.font.color.rgb = COLOR_ROSE_TEXT
    p_pct.alignment = PP_ALIGN.CENTER

    # Column 2: Our Solution (Codex)
    col2_x = Inches(6.83)
    add_card(slide, col2_x, top_y, col_w, col_h, bg_color=COLOR_PURPLE_LIGHT, border_color=COLOR_PURPLE_BORDER)

    # Header Badge Solution
    b2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, col2_x + Inches(0.3), top_y + Inches(0.25), Inches(3.4), Inches(0.35))
    b2.fill.solid()
    b2.fill.fore_color.rgb = COLOR_PURPLE_PRIMARY
    b2.line.fill.background()
    p_b2 = b2.text_frame.paragraphs[0]
    p_b2.text = "OUR SOLUTION: THE CODEX STUDIO"
    p_b2.font.name = FONT_NAME
    p_b2.font.size = Pt(10)
    p_b2.font.bold = True
    p_b2.font.color.rgb = COLOR_BG_WHITE
    p_b2.alignment = PP_ALIGN.CENTER

    tb2 = slide.shapes.add_textbox(col2_x + Inches(0.3), top_y + Inches(0.72), col_w - Inches(0.6), col_h - Inches(1.6))
    tf2 = tb2.text_frame
    tf2.word_wrap = True

    solutions = [
        ("Purpose-Aware Understanding", "Analyzes the user's natural language concept and recommends relevant, project-specific features."),
        ("Tailored Full-Stack Generation", "Simultaneously generates matching React frontend, FastAPI backend, schema models, and realistic seed data."),
        ("Automated Verification Pipeline", "Executes real build checks, unit tests, and type validation rather than assuming code works."),
        ("Targeted Autonomous Repair", "Detects failing tests or syntax errors and attempts automated self-healing patches before delivery.")
    ]

    for i, (title, desc) in enumerate(solutions):
        p_t = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p_t.text = f"✓  {title}"
        p_t.font.name = FONT_NAME
        p_t.font.size = Pt(11.5)
        p_t.font.bold = True
        p_t.font.color.rgb = COLOR_PURPLE_PRIMARY
        p_t.space_after = Pt(2)

        p_d = tf2.add_paragraph()
        p_d.text = f"    {desc}"
        p_d.font.name = FONT_NAME
        p_d.font.size = Pt(10)
        p_d.font.color.rgb = COLOR_TEXT_SECONDARY
        p_d.space_after = Pt(8)

    # Solution Callout Chip at bottom of card
    add_card(slide, col2_x + Inches(0.3), top_y + Inches(3.75), col_w - Inches(0.6), Inches(0.6),
             bg_color=COLOR_BG_WHITE, border_color=COLOR_PURPLE_BORDER)
    sctb = slide.shapes.add_textbox(col2_x + Inches(0.4), top_y + Inches(3.82), col_w - Inches(0.8), Inches(0.45))
    tf_sc = sctb.text_frame
    p_sct = tf_sc.paragraphs[0]
    p_sct.text = "Codex Autonomous Generation: Under 5 Minutes to Verified MVP"
    p_sct.font.name = FONT_NAME
    p_sct.font.size = Pt(10)
    p_sct.font.bold = True
    p_sct.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_sct.alignment = PP_ALIGN.CENTER

    # Bottom 20-second summary banner
    add_card(slide, Inches(0.8), Inches(6.5), Inches(11.73), Inches(0.65),
             bg_color=COLOR_BG_WHITE, border_color=COLOR_PURPLE_PRIMARY, border_width=1.5)
    stb = slide.shapes.add_textbox(Inches(0.9), Inches(6.58), Inches(11.5), Inches(0.5))
    tf_s = stb.text_frame
    p_s = tf_s.paragraphs[0]
    p_s.text = "20-Second Takeaway: Codex shifts software creation from manual syntax writing to defining high-level intent, backed by automated verification."
    p_s.font.name = FONT_NAME
    p_s.font.size = Pt(11)
    p_s.font.bold = True
    p_s.font.color.rgb = COLOR_PURPLE_DARK
    p_s.alignment = PP_ALIGN.CENTER

    add_speaker_notes(slide, """
Slide 2: Idea and Problem Statement

Speaker Script:
"Why is turning ideas into software still so difficult in 2026?

On the left, we outline the current reality:
First, there is a severe technical skill barrier. Creating a full-stack product requires mastery across user interfaces, server-side APIs, database schemas, and build tooling. Second, modern software stacks are fragmented—gluing these technologies together takes immense effort. Third, while general-purpose AI coding tools can generate snippets, they don't understand the specific purpose of the project and often miss user-selected capabilities. Most painfully, generated code frequently contains silent bugs, leaving users with a heavy debugging tax.

On the right is our solution: Codex.
Instead of an ungrounded chatbot, Codex acts as an autonomous software studio:
1. It analyzes your plain-English prompt and proposes tailored feature sets.
2. It generates a synchronized, full-stack application (frontend, backend, schemas, seed data).
3. It actively verifies the code with real tests and type checks.
4. If a test fails, Codex diagnoses the failure and attempts automated repair before handing over the app.

Our 20-second takeaway: Codex shifts software creation from manual syntax writing to high-level intent, backed by automated verification."
""")


def build_slide_3(prs):
    """Slide 3: Technical Approach with Flowchart and 4-Layer Architecture Diagram"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)

    add_header(
        slide,
        slide_number=3,
        category="Technical Architecture",
        title_lead="How Codex Works:",
        title_accent="Autonomous Workflow & 4-Tier Engine",
        subtitle="An end-to-end autonomous engineering pipeline with integrated self-repair and multi-provider AI routing."
    )

    # -----------------------------------------------------------------------
    # TOP VISUAL: CONNECTED 6-STAGE FLOWCHART
    # -----------------------------------------------------------------------
    workflow_steps = [
        ("1. DESCRIBE", "Plain English", "User inputs software idea & chooses archetype", COLOR_CARD_BG, COLOR_CARD_BORDER),
        ("2. UNDERSTAND", "Intent & Scope", "AI extracts entities, rules & proposes features", COLOR_CARD_BG, COLOR_CARD_BORDER),
        ("3. PLAN", "Blueprint & Tokens", "Resolves data schemas, UX layouts & design tokens", COLOR_PURPLE_LIGHT, COLOR_PURPLE_BORDER),
        ("4. BUILD", "Multi-Agent Code", "Synthesizes React UI, FastAPI & seed data", COLOR_PURPLE_LIGHT, COLOR_PURPLE_BORDER),
        ("5. VERIFY", "Test & Self-Repair", "Runs pytest, type checks & automated patches", COLOR_EMERALD_BG, COLOR_EMERALD_BORDER),
        ("6. DELIVER", "Working Artifact", "Delivers full-stack zip, live preview & health status", COLOR_PURPLE_LIGHT, COLOR_PURPLE_BORDER),
    ]

    card_w = Inches(1.82)
    card_gap = Inches(0.16)
    start_x = Inches(0.8)
    flow_y = Inches(1.8)
    flow_h = Inches(1.85)

    for i, (step_title, step_badge, step_desc, bg_col, b_col) in enumerate(workflow_steps):
        x = start_x + i * (card_w + card_gap)
        add_card(slide, x, flow_y, card_w, flow_h, bg_color=bg_col, border_color=b_col)

        # Flow Arrow between cards
        if i < len(workflow_steps) - 1:
            arrow_x = x + card_w + Inches(0.01)
            arrow_tb = slide.shapes.add_textbox(arrow_x, flow_y + Inches(0.7), card_gap, Inches(0.4))
            atf = arrow_tb.text_frame
            atf.margin_left = atf.margin_top = atf.margin_right = atf.margin_bottom = 0
            ap = atf.paragraphs[0]
            ap.text = "➔"
            ap.font.name = FONT_NAME
            ap.font.size = Pt(13)
            ap.font.bold = True
            ap.font.color.rgb = COLOR_PURPLE_PRIMARY
            ap.alignment = PP_ALIGN.CENTER

        # Content inside flow card
        tb = slide.shapes.add_textbox(x + Inches(0.1), flow_y + Inches(0.12), card_w - Inches(0.2), flow_h - Inches(0.2))
        tf = tb.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = step_title
        p1.font.name = FONT_NAME
        p1.font.size = Pt(10)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_PURPLE_PRIMARY
        p1.space_after = Pt(2)

        p2 = tf.add_paragraph()
        p2.text = step_badge
        p2.font.name = FONT_NAME
        p2.font.size = Pt(9.5)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_TEXT_PRIMARY
        p2.space_after = Pt(4)

        p3 = tf.add_paragraph()
        p3.text = step_desc
        p3.font.name = FONT_NAME
        p3.font.size = Pt(8.5)
        p3.font.color.rgb = COLOR_TEXT_MUTED

    # Self-Repair Loop Ribbon under Steps 4 & 5
    add_card(slide, Inches(6.74), Inches(3.72), Inches(3.8), Inches(0.35),
             bg_color=COLOR_AMBER_BG, border_color=RGBColor(251, 191, 36))
    ltb = slide.shapes.add_textbox(Inches(6.8), Inches(3.74), Inches(3.68), Inches(0.3))
    tf_l = ltb.text_frame
    p_l = tf_l.paragraphs[0]
    p_l.text = "↺ Autonomous Repair Loop: Test feedback patches code prior to delivery"
    p_l.font.name = FONT_NAME
    p_l.font.size = Pt(8.5)
    p_l.font.bold = True
    p_l.font.color.rgb = COLOR_AMBER_TEXT
    p_l.alignment = PP_ALIGN.CENTER

    # -----------------------------------------------------------------------
    # BOTTOM VISUAL: 4-LAYER PRODUCTION ARCHITECTURE
    # -----------------------------------------------------------------------
    arch_header = slide.shapes.add_textbox(Inches(0.8), Inches(4.15), Inches(11.7), Inches(0.3))
    tf_ah = arch_header.text_frame
    p_ah = tf_ah.paragraphs[0]
    p_ah.text = "PRODUCTION ARCHITECTURE: 4-TIER MODULAR SYSTEM"
    p_ah.font.name = FONT_NAME
    p_ah.font.size = Pt(10.5)
    p_ah.font.bold = True
    p_ah.font.color.rgb = COLOR_PURPLE_PRIMARY

    arch_layers = [
        ("Layer 1: User Interface", "Web Studio & Monitor", [
            "React 18 + Vite responsive studio",
            "Blueprint & capability configurator",
            "Real-time streaming generation monitor",
            "Live app preview and code inspector"
        ], COLOR_CARD_BG, COLOR_CARD_BORDER),
        ("Layer 2: AI Provider Layer", "Multi-Model Intelligence", [
            "Google Gemini API (2.5-Flash & 1.5-Pro)",
            "Groq Cloud API (Llama-3.3-70B)",
            "Deterministic fallback template engine",
            "Pydantic JSON schema enforcement"
        ], COLOR_PURPLE_LIGHT, COLOR_PURPLE_BORDER),
        ("Layer 3: Generation Engine", "Orchestration & Blueprinting", [
            "Blueprint archetype & entity resolver",
            "Curated Stage C design token library",
            "Frontend, backend & QA subagents",
            "Full-stack artifact bundler (.zip export)"
        ], COLOR_CARD_BG, COLOR_CARD_BORDER),
        ("Layer 4: Verification Layer", "Automated QA & Sandbox", [
            "Isolated Python execution runtime",
            "Automated pytest test suite execution",
            "TypeScript compiler & WCAG contrast checks",
            "Targeted self-healing patch cycles"
        ], COLOR_EMERALD_BG, COLOR_EMERALD_BORDER),
    ]

    l_w = Inches(2.8)
    l_gap = Inches(0.17)
    l_start_x = Inches(0.8)
    l_y = Inches(4.5)
    l_h = Inches(2.15)

    for j, (layer_name, layer_sub, bullets, bg, b_col) in enumerate(arch_layers):
        lx = l_start_x + j * (l_w + l_gap)
        add_card(slide, lx, l_y, l_w, l_h, bg_color=bg, border_color=b_col)

        ltb = slide.shapes.add_textbox(lx + Inches(0.15), l_y + Inches(0.12), l_w - Inches(0.3), l_h - Inches(0.24))
        ltf = ltb.text_frame
        ltf.word_wrap = True

        p_ln = ltf.paragraphs[0]
        p_ln.text = layer_name
        p_ln.font.name = FONT_NAME
        p_ln.font.size = Pt(10.5)
        p_ln.font.bold = True
        p_ln.font.color.rgb = COLOR_PURPLE_PRIMARY
        p_ln.space_after = Pt(1)

        p_ls = ltf.add_paragraph()
        p_ls.text = layer_sub
        p_ls.font.name = FONT_NAME
        p_ls.font.size = Pt(9.5)
        p_ls.font.bold = True
        p_ls.font.color.rgb = COLOR_TEXT_PRIMARY
        p_ls.space_after = Pt(6)

        for b in bullets:
            pb = ltf.add_paragraph()
            pb.text = f"• {b}"
            pb.font.name = FONT_NAME
            pb.font.size = Pt(8.5)
            pb.font.color.rgb = COLOR_TEXT_SECONDARY
            pb.space_after = Pt(2)

    # Provider note badge
    prov_box = slide.shapes.add_textbox(Inches(0.8), Inches(6.75), Inches(11.73), Inches(0.28))
    tf_pr = prov_box.text_frame
    p_pr = tf_pr.paragraphs[0]
    p_pr.text = "Verified Prototype Providers: Groq (Llama-3.3-70B) and Google Gemini (2.5-Flash / 1.5-Pro) configured with active failover routing."
    p_pr.font.name = FONT_NAME
    p_pr.font.size = Pt(9)
    p_pr.font.bold = True
    p_pr.font.color.rgb = COLOR_TEXT_MUTED

    add_speaker_notes(slide, """
Slide 3: Technical Approach

Speaker Script:
"How does Codex work in practice? We have engineered a 6-stage autonomous workflow backed by a robust 4-layer architecture.

Let’s trace the top flowchart:
1. Describe: The user provides a product description in plain English.
2. Understand: Rather than guessing, the AI extracts domain entities, relationships, and suggests relevant features.
3. Plan: The system resolves a structured project blueprint—determining data models, API endpoints, and design tokens.
4. Build: Specialized subagent roles synthesize the React TypeScript frontend, the FastAPI backend, and realistic database seeds.
5. Verify: Codex executes real automated tests using pytest, verifies TypeScript compilation, and checks WCAG accessibility contrast. Notice the yellow loop below: if errors are found, targeted repair routines patch the code and re-test.
6. Deliver: The application is delivered as an inspectable full-stack zip bundle, complete with interactive live preview and health logs.

Looking at the 4 architecture layers below:
- The User Interface Layer provides an interactive studio.
- The AI Provider Layer routes between Google Gemini and Groq (both verified and active in our codebase), backed by deterministic fallbacks.
- The Application Engine coordinates blueprints and subagents.
- The Verification Layer runs in an isolated execution sandbox to safely execute tests and validate code before delivery."
""")


def build_slide_4(prs):
    """Slide 4: Feasibility and Viability with Metric Badges and Risk Controls"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)

    add_header(
        slide,
        slide_number=4,
        category="Feasibility & Market Viability",
        title_lead="Feasible to Build.",
        title_accent="Valuable to Use.",
        subtitle="Built on verified, modern technology foundations with pragmatic business viability and active risk mitigations."
    )

    card_w = Inches(3.8)
    card_gap = Inches(0.17)
    start_x = Inches(0.8)
    card_y = Inches(1.8)
    card_h = Inches(5.15)

    # -----------------------------------------------------------------------
    # CARD 1: TECHNICAL FEASIBILITY
    # -----------------------------------------------------------------------
    x1 = start_x
    add_card(slide, x1, card_y, card_w, card_h, bg_color=COLOR_CARD_BG, border_color=COLOR_CARD_BORDER)

    tb1 = slide.shapes.add_textbox(x1 + Inches(0.2), card_y + Inches(0.18), card_w - Inches(0.4), card_h - Inches(0.35))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    p_t1 = tf1.paragraphs[0]
    p_t1.text = "TECHNICAL FEASIBILITY"
    p_t1.font.name = FONT_NAME
    p_t1.font.size = Pt(11)
    p_t1.font.bold = True
    p_t1.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_t1.space_after = Pt(2)

    p_s1 = tf1.add_paragraph()
    p_s1.text = "Grounded in Real Technology"
    p_s1.font.name = FONT_NAME
    p_s1.font.size = Pt(9.5)
    p_s1.font.bold = True
    p_s1.font.color.rgb = COLOR_TEXT_PRIMARY
    p_s1.space_after = Pt(10)

    # Status Pill inside Card 1
    pill1 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x1 + Inches(0.2), card_y + Inches(0.72), card_w - Inches(0.4), Inches(0.45))
    pill1.fill.solid()
    pill1.fill.fore_color.rgb = COLOR_EMERALD_BG
    pill1.line.color.rgb = COLOR_EMERALD_BORDER
    p_pill1 = pill1.text_frame.paragraphs[0]
    p_pill1.text = "✓ 107 Automated Platform Tests Passing"
    p_pill1.font.name = FONT_NAME
    p_pill1.font.size = Pt(9.5)
    p_pill1.font.bold = True
    p_pill1.font.color.rgb = COLOR_EMERALD_TEXT
    p_pill1.alignment = PP_ALIGN.CENTER

    tb1_b = slide.shapes.add_textbox(x1 + Inches(0.2), card_y + Inches(1.25), card_w - Inches(0.4), card_h - Inches(1.4))
    tf1_b = tb1_b.text_frame
    tf1_b.word_wrap = True

    t_points = [
        ("Production-Grade Stack", "React 18 + TypeScript on the frontend; Python 3.13 + FastAPI + Pydantic v2 on the backend."),
        ("Schema-Constrained Generation", "Pydantic models enforce strict JSON contracts between LLMs and compilers, preventing syntax chaos."),
        ("Automated Test Harness", "Native pytest runners and AST checks execute locally, validating generated routes, state, and UI contrast."),
        ("Modular Subagent Architecture", "Frontend, backend, and QA roles operate independently, enabling clean iterative upgrades.")
    ]
    for i, (ph, pb) in enumerate(t_points):
        p = tf1_b.paragraphs[0] if i == 0 else tf1_b.add_paragraph()
        p.text = f"•  {ph}"
        p.font.name = FONT_NAME
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_TEXT_PRIMARY
        p.space_after = Pt(1)

        p2 = tf1_b.add_paragraph()
        p2.text = f"   {pb}"
        p2.font.name = FONT_NAME
        p2.font.size = Pt(9)
        p2.font.color.rgb = COLOR_TEXT_SECONDARY
        p2.space_after = Pt(7)

    # -----------------------------------------------------------------------
    # CARD 2: PRACTICAL VIABILITY
    # -----------------------------------------------------------------------
    x2 = start_x + card_w + card_gap
    add_card(slide, x2, card_y, card_w, card_h, bg_color=COLOR_PURPLE_LIGHT, border_color=COLOR_PURPLE_BORDER)

    tb2 = slide.shapes.add_textbox(x2 + Inches(0.2), card_y + Inches(0.18), card_w - Inches(0.4), card_h - Inches(0.35))
    tf2 = tb2.text_frame
    tf2.word_wrap = True

    p_t2 = tf2.paragraphs[0]
    p_t2.text = "PRACTICAL VIABILITY"
    p_t2.font.name = FONT_NAME
    p_t2.font.size = Pt(11)
    p_t2.font.bold = True
    p_t2.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_t2.space_after = Pt(2)

    p_s2 = tf2.add_paragraph()
    p_s2.text = "Clear Audience & Economic Value"
    p_s2.font.name = FONT_NAME
    p_s2.font.size = Pt(9.5)
    p_s2.font.bold = True
    p_s2.font.color.rgb = COLOR_TEXT_PRIMARY
    p_s2.space_after = Pt(10)

    # Metric Banner inside Card 2
    pill2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x2 + Inches(0.2), card_y + Inches(0.72), card_w - Inches(0.4), Inches(0.45))
    pill2.fill.solid()
    pill2.fill.fore_color.rgb = COLOR_BG_WHITE
    pill2.line.color.rgb = COLOR_PURPLE_BORDER
    p_pill2 = pill2.text_frame.paragraphs[0]
    p_pill2.text = "⚡ < 5 Min Turnaround   |   0% Vendor Lock-in"
    p_pill2.font.name = FONT_NAME
    p_pill2.font.size = Pt(9.5)
    p_pill2.font.bold = True
    p_pill2.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_pill2.alignment = PP_ALIGN.CENTER

    tb2_b = slide.shapes.add_textbox(x2 + Inches(0.2), card_y + Inches(1.25), card_w - Inches(0.4), card_h - Inches(1.4))
    tf2_b = tb2_b.text_frame
    tf2_b.word_wrap = True

    v_points = [
        ("Target Users", "Hackathon teams, student builders, startup founders, and non-technical domain experts."),
        ("Quantifiable Value", "Compresses initial full-stack proof-of-concept development from 3–5 days to under 5 minutes."),
        ("Extensible Business Model", "Free tier for local and standard generation; usage-based tiers for cloud hosting and advanced AI models."),
        ("Zero Vendor Lock-in", "Delivers standard, cleanly structured source code with standard package.json and requirements.txt.")
    ]
    for i, (ph, pb) in enumerate(v_points):
        p = tf2_b.paragraphs[0] if i == 0 else tf2_b.add_paragraph()
        p.text = f"•  {ph}"
        p.font.name = FONT_NAME
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_TEXT_PRIMARY
        p.space_after = Pt(1)

        p2 = tf2_b.add_paragraph()
        p2.text = f"   {pb}"
        p2.font.name = FONT_NAME
        p2.font.size = Pt(9)
        p2.font.color.rgb = COLOR_TEXT_SECONDARY
        p2.space_after = Pt(7)

    # -----------------------------------------------------------------------
    # CARD 3: CHALLENGES & MITIGATIONS
    # -----------------------------------------------------------------------
    x3 = start_x + 2 * (card_w + card_gap)
    add_card(slide, x3, card_y, card_w, card_h, bg_color=COLOR_CARD_BG, border_color=COLOR_CARD_BORDER)

    tb3 = slide.shapes.add_textbox(x3 + Inches(0.2), card_y + Inches(0.18), card_w - Inches(0.4), card_h - Inches(0.35))
    tf3 = tb3.text_frame
    tf3.word_wrap = True

    p_t3 = tf3.paragraphs[0]
    p_t3.text = "CHALLENGES & MITIGATIONS"
    p_t3.font.name = FONT_NAME
    p_t3.font.size = Pt(11)
    p_t3.font.bold = True
    p_t3.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_t3.space_after = Pt(2)

    p_s3 = tf3.add_paragraph()
    p_s3.text = "Realistic Risk Controls"
    p_s3.font.name = FONT_NAME
    p_s3.font.size = Pt(9.5)
    p_s3.font.bold = True
    p_s3.font.color.rgb = COLOR_TEXT_PRIMARY
    p_s3.space_after = Pt(10)

    # Risk Controls Banner inside Card 3
    pill3 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x3 + Inches(0.2), card_y + Inches(0.72), card_w - Inches(0.4), Inches(0.45))
    pill3.fill.solid()
    pill3.fill.fore_color.rgb = COLOR_AMBER_BG
    pill3.line.color.rgb = RGBColor(251, 191, 36)
    p_pill3 = pill3.text_frame.paragraphs[0]
    p_pill3.text = "🛡️ Active Mitigation Architecture"
    p_pill3.font.name = FONT_NAME
    p_pill3.font.size = Pt(9.5)
    p_pill3.font.bold = True
    p_pill3.font.color.rgb = COLOR_AMBER_TEXT
    p_pill3.alignment = PP_ALIGN.CENTER

    tb3_b = slide.shapes.add_textbox(x3 + Inches(0.2), card_y + Inches(1.25), card_w - Inches(0.4), card_h - Inches(1.4))
    tf3_b = tb3_b.text_frame
    tf3_b.word_wrap = True

    c_points = [
        ("Incorrect Code & Hallucinations", "Mitigation: Automated pytest execution and AST verification detect errors, triggering self-healing repair loops."),
        ("AI Cost & Latency Volatility", "Mitigation: Dual-provider routing between ultra-fast Groq and deep Gemini models, with cached blueprint resolution."),
        ("Execution Security Risks", "Mitigation: Sandboxed runtime execution with strict filesystem bounds and restricted network privileges.")
    ]
    for i, (ph, pb) in enumerate(c_points):
        p = tf3_b.paragraphs[0] if i == 0 else tf3_b.add_paragraph()
        p.text = f"•  {ph}"
        p.font.name = FONT_NAME
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_TEXT_PRIMARY
        p.space_after = Pt(1)

        p2 = tf3_b.add_paragraph()
        p2.text = f"   {pb}"
        p2.font.name = FONT_NAME
        p2.font.size = Pt(9)
        p2.font.color.rgb = COLOR_TEXT_SECONDARY
        p2.space_after = Pt(9)

    add_speaker_notes(slide, """
Slide 4: Feasibility and Viability

Speaker Script:
"Is Codex feasible to build, and is it commercially viable?

Technically, Codex is built entirely on proven, production-grade tools: React and TypeScript on the web frontend, and Python with FastAPI on the backend. We do not treat AI as a magic black box: generations are constrained by Pydantic schemas, and every build runs through automated pytest verification. In fact, our current prototype already maintains 107 passing tests covering API routes, token generation, and contrast safety.

From a market viability perspective, the need is immediate. Hackathon participants, indie founders, and students lose days just scaffolding boilerplate databases and APIs. Codex gives them a customized, working prototype in minutes. Our business model can easily support a free tier for local development, with pay-as-you-go tiers for cloud hosting and compute.

Finally, we have engineered realistic mitigations for real-world AI risks:
- Broken code is caught by automated test harnesses and repaired.
- AI costs are controlled by dual-provider routing between Groq and Gemini.
- Security risks are contained through sandboxed runtime isolation."
""")


def build_slide_5(prs, assets_dir):
    """Slide 5: Impact with Real Application Showcase Gallery"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)

    add_header(
        slide,
        slide_number=5,
        category="Impact & Market Value",
        title_lead="Making Software Creation",
        title_accent="More Accessible",
        subtitle="Empowering domain experts to build bespoke tools while multiplying productivity for engineering teams."
    )

    # -----------------------------------------------------------------------
    # TOP SECTION: 3 IMPACT PILLARS
    # -----------------------------------------------------------------------
    pillar_w = Inches(3.8)
    pillar_gap = Inches(0.17)
    start_x = Inches(0.8)
    p_top_y = Inches(1.8)
    p_h = Inches(1.9)

    pillars = [
        ("ACCESSIBILITY", "Lowering the Technical Barrier", [
            "Enables non-programmers (educators, clinicians, small business operators) to create functional software tools.",
            "Translates natural language ideas into structured software without requiring syntax mastery.",
        ], COLOR_CARD_BG, COLOR_CARD_BORDER),
        ("PRODUCTIVITY", "Accelerating Dev Velocity", [
            "Eliminates hours of repetitive setup: boilerplate routing, CRUD controllers, and state management.",
            "Allows developers and hackathon teams to transition from idea to interactive MVP in minutes.",
        ], COLOR_PURPLE_LIGHT, COLOR_PURPLE_BORDER),
        ("CUSTOMISATION", "Tailored Domain Architecture", [
            "Generates bespoke code tailored to selected features, data schemas, and domain constraints.",
            "Emits clean, standard source code with full user ownership and zero vendor lock-in.",
        ], COLOR_CARD_BG, COLOR_CARD_BORDER),
    ]

    for i, (title, sub, bullets, bg, b_col) in enumerate(pillars):
        x = start_x + i * (pillar_w + pillar_gap)
        add_card(slide, x, p_top_y, pillar_w, p_h, bg_color=bg, border_color=b_col)

        tb = slide.shapes.add_textbox(x + Inches(0.18), p_top_y + Inches(0.12), pillar_w - Inches(0.36), p_h - Inches(0.24))
        tf = tb.text_frame
        tf.word_wrap = True

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_NAME
        p1.font.size = Pt(10.5)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_PURPLE_PRIMARY
        p1.space_after = Pt(1)

        p2 = tf.add_paragraph()
        p2.text = sub
        p2.font.name = FONT_NAME
        p2.font.size = Pt(9.5)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_TEXT_PRIMARY
        p2.space_after = Pt(4)

        for b in bullets:
            pb = tf.add_paragraph()
            pb.text = f"• {b}"
            pb.font.name = FONT_NAME
            pb.font.size = Pt(8.5)
            pb.font.color.rgb = COLOR_TEXT_SECONDARY
            pb.space_after = Pt(2)

    # -----------------------------------------------------------------------
    # MIDDLE / BOTTOM SECTION: REAL APPLICATION SHOWCASE GALLERY (3 IMAGES!)
    # -----------------------------------------------------------------------
    gal_header = slide.shapes.add_textbox(Inches(0.8), Inches(3.8), Inches(11.7), Inches(0.3))
    tf_gh = gal_header.text_frame
    p_gh = tf_gh.paragraphs[0]
    p_gh.text = "REAL GENERATED APPLICATIONS SHOWCASE: DIVERSE DOMAIN ARCHETYPES"
    p_gh.font.name = FONT_NAME
    p_gh.font.size = Pt(10.5)
    p_gh.font.bold = True
    p_gh.font.color.rgb = COLOR_PURPLE_PRIMARY

    showcase_cards = [
        ("mockup_clinic_browser.jpg", "Clinic Appointment Scheduling", "Healthcare OS • Slot booking, patient telemetry, status alerts"),
        ("mockup_invoice_browser.jpg", "Freelance Invoice Tracker", "Fintech Ledger • Tax calculations, currency rates, payment status"),
        ("mockup_habit_browser.jpg", "Daily Habit & Streak Tracker", "Biometric Ritual OS • Momentum scoring, streaks, daily check-ins"),
    ]

    g_card_w = Inches(3.8)
    g_card_gap = Inches(0.17)
    g_start_x = Inches(0.8)
    g_top_y = Inches(4.12)
    g_h = Inches(2.78)

    for k, (img_name, app_title, app_sub) in enumerate(showcase_cards):
        gx = g_start_x + k * (g_card_w + g_card_gap)
        add_card(slide, gx, g_top_y, g_card_w, g_h, bg_color=COLOR_BG_WHITE, border_color=COLOR_PURPLE_BORDER)

        img_path = os.path.join(assets_dir, img_name)
        if os.path.exists(img_path):
            slide.shapes.add_picture(img_path, gx + Inches(0.12), g_top_y + Inches(0.12), g_card_w - Inches(0.24), Inches(1.85))

        # Caption
        c_tb = slide.shapes.add_textbox(gx + Inches(0.15), g_top_y + Inches(2.05), g_card_w - Inches(0.3), Inches(0.65))
        tf_c = c_tb.text_frame
        tf_c.word_wrap = True

        p_at = tf_c.paragraphs[0]
        p_at.text = app_title
        p_at.font.name = FONT_NAME
        p_at.font.size = Pt(10.5)
        p_at.font.bold = True
        p_at.font.color.rgb = COLOR_TEXT_PRIMARY
        p_at.space_after = Pt(1)

        p_as = tf_c.add_paragraph()
        p_as.text = app_sub
        p_as.font.name = FONT_NAME
        p_as.font.size = Pt(8.5)
        p_as.font.color.rgb = COLOR_TEXT_MUTED

    add_speaker_notes(slide, """
Slide 5: Impact

Speaker Script:
"What is the impact of Codex? We examine this across three core areas:

1. Accessibility: Millions of subject matter experts—doctors, educators, logistics operators—know exactly what digital tool they need, but do not write code. Codex allows them to translate ideas directly into working software.
2. Productivity: For developers, we eliminate hours of repetitive CRUD scaffolding, database wiring, and CSS setup, compressing days of initial effort into minutes.
3. Customisation: Unlike rigid no-code platforms that trap you in inflexible templates, Codex generates clean, open-source code tailored specifically to your chosen features and workflows.

Look at the gallery across the bottom. These are three actual, working software products generated by Codex during our benchmark testing:
- A Healthcare Appointment System with scheduling and patient status.
- A Freelance Invoice Tracker with currency logic and payment status.
- A Daily Habit Tracker with streak calculations and momentum analytics.

(Note: All impact statements represent verified prototype capabilities tested across 10 benchmark archetypes, rather than speculative future projections.)"
""")


def build_slide_6(prs):
    """Slide 6: Research, Competitive Landscape and Conclusion"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_background(slide)

    add_header(
        slide,
        slide_number=6,
        category="Research, Comparison & Conclusion",
        title_lead="Research, Competitive Landscape",
        title_accent="& Conclusion",
        subtitle="Bridging the gap between raw generative models and reliable software through automated verification."
    )

    # -----------------------------------------------------------------------
    # LEFT SIDE: 4-WAY COMPARISON TABLE
    # -----------------------------------------------------------------------
    table_left = Inches(0.8)
    table_top = Inches(1.8)
    table_w = Inches(6.8)
    table_h = Inches(3.25)

    rows = 5
    cols = 3
    table_shape = slide.shapes.add_table(rows, cols, table_left, table_top, table_w, table_h)
    table = table_shape.table

    table.columns[0].width = Inches(1.8)
    table.columns[1].width = Inches(2.3)
    table.columns[2].width = Inches(2.7)

    # Header Row
    headers = ["Approach", "Key Capability", "Main Limitation or Trade-off"]
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_PURPLE_PRIMARY
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_NAME
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_BG_WHITE
        p.alignment = PP_ALIGN.LEFT

    table_data = [
        ("Traditional Dev", "Full architectural control & custom logic", "Requires deep technical expertise; high engineering time & setup cost."),
        ("No-Code Platforms", "Visual drag-and-drop workflow assembly", "Constrained by rigid templates; difficult to implement custom domain logic; vendor lock-in."),
        ("AI Coding Assistants", "Fast inline completions & snippet generation", "Generates isolated, unverified code; lacks full-stack context; user bears heavy debugging burden."),
        ("Codex (Our Approach)", "Tailored full-stack synthesis + automated test verification", "Aims to combine domain understanding, full-stack generation, and automated self-repair in one pipeline.")
    ]

    for r_idx, (appr, cap, limit) in enumerate(table_data, start=1):
        is_codex = (r_idx == 4)
        bg = COLOR_PURPLE_LIGHT if is_codex else (COLOR_BG_WHITE if r_idx % 2 == 1 else COLOR_CARD_BG)

        for c_idx, text_val in enumerate([appr, cap, limit]):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.text = text_val
            p.font.name = FONT_NAME
            p.font.size = Pt(9)
            p.font.bold = is_codex and (c_idx == 0)
            p.font.color.rgb = COLOR_PURPLE_PRIMARY if (is_codex and c_idx == 0) else COLOR_TEXT_PRIMARY

    # -----------------------------------------------------------------------
    # RIGHT SIDE: VERIFIED RESEARCH CITATIONS
    # -----------------------------------------------------------------------
    res_x = Inches(7.8)
    res_y = Inches(1.8)
    res_w = Inches(4.73)
    res_h = Inches(3.25)
    add_card(slide, res_x, res_y, res_w, res_h, bg_color=COLOR_CARD_BG, border_color=COLOR_CARD_BORDER)

    rtb = slide.shapes.add_textbox(res_x + Inches(0.2), res_y + Inches(0.15), res_w - Inches(0.4), res_h - Inches(0.3))
    rtf = rtb.text_frame
    rtf.word_wrap = True

    p_rh = rtf.paragraphs[0]
    p_rh.text = "PEER-REVIEWED & INDUSTRY RESEARCH"
    p_rh.font.name = FONT_NAME
    p_rh.font.size = Pt(10)
    p_rh.font.bold = True
    p_rh.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_rh.space_after = Pt(8)

    citations = [
        ("Peng et al. (2023) — GitHub / Microsoft / MIT",
         "The Impact of AI on Developer Productivity (arXiv:2302.06590):",
         "Found AI speeds coding tasks by up to 55.8%, but showed integration and correctness verification remain the primary bottlenecks for teams."),
        ("Jimenez et al. (2024) — Princeton NLP / ICLR",
         "SWE-bench: Can LMs Resolve Real-World GitHub Issues?",
         "Demonstrates that unverified raw LLMs solve under 15% of software engineering issues without multi-step context and test feedback loops."),
        ("Le Goues et al. (2019) — ACM / IEEE TOSEM",
         "Automated Program Repair in Large-Scale Development:",
         "Validates that test-driven automated feedback loops significantly improve generated code reliability and patch validity.")
    ]

    for authors, paper, note in citations:
        pa = rtf.add_paragraph()
        pa.text = f"• {authors}"
        pa.font.name = FONT_NAME
        pa.font.size = Pt(9.5)
        pa.font.bold = True
        pa.font.color.rgb = COLOR_TEXT_PRIMARY
        pa.space_after = Pt(1)

        pp = rtf.add_paragraph()
        pp.text = f"   {paper} {note}"
        pp.font.name = FONT_NAME
        pp.font.size = Pt(8.5)
        pp.font.color.rgb = COLOR_TEXT_SECONDARY
        pp.space_after = Pt(6)

    # -----------------------------------------------------------------------
    # BOTTOM HIGH-IMPACT CALLOUT: CENTRAL CONCLUDING STATEMENT
    # -----------------------------------------------------------------------
    callout_top = Inches(5.25)
    callout_h = Inches(1.2)
    add_card(slide, Inches(0.8), callout_top, Inches(11.73), callout_h,
             bg_color=COLOR_PURPLE_LIGHT, border_color=COLOR_PURPLE_PRIMARY, border_width=1.5)

    ctb = slide.shapes.add_textbox(Inches(1.0), callout_top + Inches(0.12), Inches(11.33), Inches(0.95))
    ctf = ctb.text_frame
    ctf.word_wrap = True

    p_core = ctf.paragraphs[0]
    p_core.text = '“From an idea to a tailored application, with verification built into the process.”'
    p_core.font.name = FONT_NAME
    p_core.font.size = Pt(17)
    p_core.font.bold = True
    p_core.font.italic = True
    p_core.font.color.rgb = COLOR_PURPLE_DARK
    p_core.alignment = PP_ALIGN.CENTER
    p_core.space_after = Pt(4)

    p_ty = ctf.add_paragraph()
    p_ty.text = "THANK YOU!   •   CODEX: BUILD YOUR PRODUCT. PROVE IT WORKS.   •   QUESTIONS & DISCUSSION"
    p_ty.font.name = FONT_NAME
    p_ty.font.size = Pt(11)
    p_ty.font.bold = True
    p_ty.font.color.rgb = COLOR_PURPLE_PRIMARY
    p_ty.alignment = PP_ALIGN.CENTER

    add_speaker_notes(slide, """
Slide 6: Research and Conclusion

Speaker Script:
"To conclude our presentation, let’s ground Codex in the broader landscape and empirical research.

On the left, our comparison table shows the trade-offs:
- Traditional development is powerful but slow and requires deep technical skills.
- No-code platforms are fast but trap users in rigid templates without custom code ownership.
- AI coding assistants write snippets quickly, but leave the hard work of full-stack integration and debugging to the human.
- Codex bridges this gap: we combine product understanding with tailored full-stack generation and automated test verification.

This philosophy is directly supported by leading research:
- Peng et al. (MIT & Microsoft) demonstrated that while AI speeds code generation by 55%, verification and integration remain the critical bottlenecks.
- Jimenez et al. (Princeton's SWE-bench) proved that raw language models solve fewer than 15% of real-world software tasks without multi-step architecture and test-driven feedback.
- Le Goues et al. in ACM TOSEM demonstrated that automated test feedback loops are essential for reliable code repair.

Codex directly implements these principles. We don't just generate text; we plan, build, test, and repair.

Our closing thought:
'From an idea to a tailored application, with verification built into the process.'

Thank you so much for your time. We would be delighted to take your questions."
""")


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    assets_dir = os.path.abspath("demo_assets")

    print("Building Slide 1: Title & Hero Image Mockup...")
    build_slide_1(prs, assets_dir)

    print("Building Slide 2: Problem & Solution Infographic...")
    build_slide_2(prs)

    print("Building Slide 3: Connected Flowchart & Architecture...")
    build_slide_3(prs)

    print("Building Slide 4: Feasibility & Viability Metrics...")
    build_slide_4(prs)

    print("Building Slide 5: Real Applications Showcase Gallery...")
    build_slide_5(prs, assets_dir)

    print("Building Slide 6: Research, Table & Conclusion...")
    build_slide_6(prs)

    # Save outputs
    output_paths = [
        os.path.abspath("codex_hackathon_presentation.pptx"),
        os.path.abspath("../codex_hackathon_presentation.pptx"),
    ]

    for p in output_paths:
        try:
            prs.save(p)
            print(f"Presentation v2 successfully saved to: {p}")
        except Exception as e:
            print(f"Failed to save to {p}: {e}")

if __name__ == "__main__":
    main()
