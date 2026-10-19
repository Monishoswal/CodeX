import os
import shutil
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(ROOT)
WEB_PUBLIC = os.path.join(ROOT, 'apps', 'web', 'public')
SHOWCASE_DIR = os.path.join(PROJECT_ROOT, 'showcase')

def setup_assets():
    for base in [WEB_PUBLIC, SHOWCASE_DIR]:
        os.makedirs(os.path.join(base, 'assets', 'css'), exist_ok=True)
        os.makedirs(os.path.join(base, 'assets', 'js', 'vendor'), exist_ok=True)
        os.makedirs(os.path.join(base, 'assets', 'img'), exist_ok=True)

    files_to_copy = [
        ('demo_assets/css/style.css', 'assets/css/style.css'),
        ('demo_assets/js/main.js', 'assets/js/main.js'),
        ('demo_assets/js/sphere.js', 'assets/js/sphere.js'),
        ('demo_assets/js/track.js', 'assets/js/track.js'),
        ('demo_assets/js/vendor/lenis.min.js', 'assets/js/vendor/lenis.min.js'),
        ('demo_assets/img/profile.jpg', 'assets/img/profile.jpg'),
        ('demo_assets/aicommon-symbol.svg', 'aicommon-symbol.svg'),
        ('demo_assets/favicon.svg', 'favicon.svg')
    ]

    for src_rel, dst_rel in files_to_copy:
        src = os.path.join(PROJECT_ROOT, src_rel)
        if os.path.exists(src):
            for base in [WEB_PUBLIC, SHOWCASE_DIR]:
                dst = os.path.join(base, dst_rel)
                shutil.copy2(src, dst)
    print("Assets deployed.")

def build_demo_page():
    raw_path = os.path.join(PROJECT_ROOT, 'demo_clean.html')
    if not os.path.exists(raw_path):
        print(f"File not found: {raw_path}")
        return

    with open(raw_path, 'r', encoding='utf-8') as f:
        html = f.read()

    # Normalize paths
    html = html.replace('href="/favicon.svg', 'href="favicon.svg')
    html = html.replace("src='assets/js/track.js'", "src='assets/js/track.js'")

    # Save to both destinations
    for dest in [
        os.path.join(WEB_PUBLIC, 'demo.html'),
        os.path.join(SHOWCASE_DIR, 'demo.html')
    ]:
        with open(dest, 'w', encoding='utf-8') as f:
            f.write(html)
    print("demo.html written to web/public and showcase/")

def build_codex_showcase():
    raw_path = os.path.join(PROJECT_ROOT, 'demo_clean.html')
    with open(raw_path, 'r', encoding='utf-8') as f:
        html = f.read()

    # Replace meta & titles
    html = html.replace('AI COMMON｜経営者のためのAI顧問', 'CODEX STUDIO ｜ Autonomous AI Engine & Platform')
    html = html.replace(
        'AI COMMON は、経営者のためのAI顧問です。どの仕事をAIに任せ、どの仕事を人が磨くか。その線引きを社長と一緒に決めます。',
        'CODEX STUDIO は、自然言語の意図から型安全なフルスタック・ソフトウェアを自律生成する次世代AIプラットフォームです。'
    )
    html = html.replace('経営者のためのAI顧問。', 'Autonomous AI Software Engine & Studio.')
    
    # Replace loader characters
    # Look for loader__line
    loader_old = 'AI COMMON'
    loader_new = 'CODEX STUDIO'
    html = html.replace('>Hello, I’m</span>', '>SYSTEM INITIALIZING:</span>')
    html = html.replace('AI COMMON', 'CODEX STUDIO')

    # Replace hero text
    html = html.replace('BRANDING IN THE AI ERA', 'AUTONOMOUS SOFTWARE COMPILATION')
    html = html.replace('BETWEEN AI AND HUMANS', 'FROM INTENT TO PRODUCTION')
    html = html.replace('経営者のためのAI顧問', '自然言語から、高信頼なフルスタック・システムへ')
    html = html.replace('TOKYO, 2026', 'GLOBAL & DISTRIBUTED / 2026')

    # Update Navigation Links
    html = html.replace('href="#philosophy">Philosophy', 'href="#philosophy">Engine')
    html = html.replace('href="#profile">Profile', 'href="#architecture">Architecture')
    html = html.replace('href="#process">Process', 'href="#pipeline">Pipeline')
    html = html.replace('href="#pricing">Pricing', 'href="#tiers">Pricing')
    html = html.replace('href="#contact">Contact', 'href="#access">Launch Studio')

    # Replace philosophy headline
    html = html.replace('作業は全て、AIに任せる。', 'ボイラープレートは全て、AIエンジンに委ねる。')

    # Add quick launch button to CodeX Studio Web App
    nav_button = '''<a class="btn btn--header" href="/" style="display:inline-flex;align-items:center;padding:8px 18px;background:#756044;color:#0a0a09;font-weight:600;font-size:13px;border-radius:999px;text-decoration:none;margin-left:16px;letter-spacing:0.05em;transition:all 0.2s ease;">ENTER STUDIO APP &rarr;</a>'''
    html = html.replace('</nav>', f'{nav_button}</nav>')

    # Write out to showcase.html and showcase/index.html
    for dest in [
        os.path.join(WEB_PUBLIC, 'showcase.html'),
        os.path.join(SHOWCASE_DIR, 'index.html')
    ]:
        with open(dest, 'w', encoding='utf-8') as f:
            f.write(html)
    print("showcase.html and showcase/index.html written successfully!")

if __name__ == '__main__':
    setup_assets()
    build_demo_page()
    build_codex_showcase()
