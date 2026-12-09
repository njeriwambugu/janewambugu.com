import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "styles.css").read_text(encoding="utf-8")
SCRIPT = (ROOT / "script.js").read_text(encoding="utf-8")


def section_markup(section_id):
    match = re.search(
        rf'<section\b(?=[^>]*\bid=["\']{re.escape(section_id)}["\'])[^>]*>(.*?)</section>',
        HTML,
        re.IGNORECASE | re.DOTALL,
    )
    if not match:
        raise AssertionError(f"Missing section #{section_id}")
    return match.group(0)


def skill_panel_markup(panel_id, following_panel_id):
    skills = section_markup("skills")
    start = skills.index(f'data-skill-panel="{panel_id}"')
    end = skills.index(f'data-skill-panel="{following_panel_id}"', start)
    return skills[start:end]


class PortfolioContentTests(unittest.TestCase):
    def test_projects_grid_restores_all_project_cards_and_removes_standalone_reel(self):
        projects = section_markup("projects")
        grid = re.search(r'<div class="projects-grid">([\s\S]*?)</section>', projects)
        self.assertIsNotNone(grid)
        titles = re.findall(r'<h3\b(?=[^>]*class="project-title")[^>]*>([^<]+)</h3>', grid.group(1))
        expected_titles = [
            "eSoma - Teacher Frontend",
            "eSoma - School Admin Frontend",
            "eSoma - Parent Frontend",
            "System Admin Panel",
            "Tic-Tac-Toe Game",
            "ODD NUMBER NINJA",
            "EVENBLADE",
            "COUNT & CRAWL",
            "Mammal-Crash",
            "Math Champ",
            "Miradi Tech Tribe",
            "Dukalite",
            "Customer Churn Prediction",
            "Weather App",
            "Image Classification System",
            "EsomaKids",
            "Business Cards",
            "Posters",
            "Ads",
        ]
        self.assertEqual(titles, expected_titles)
        self.assertIn('href="https://github.com/njeriwambugu/evenblade"', grid.group(1))
        self.assertNotIn('id="project-reel"', HTML)
        self.assertNotIn("Project Reel", HTML)

    def test_esoma_frontends_and_full_stack_admin_panel_are_present_as_role_outcome_cards(self):
        projects = section_markup("projects")
        expected = {
            "eSoma - Teacher Frontend": "Frontend",
            "eSoma - School Admin Frontend": "Frontend",
            "eSoma - Parent Frontend": "Frontend",
            "System Admin Panel": "Full-stack",
        }
        cards = re.findall(r'<article\b[\s\S]*?</article>', projects)
        for title, role in expected.items():
            with self.subTest(project=title):
                markup = next((card for card in cards if title in card), None)
                self.assertIsNotNone(markup, f"Missing coding project card for {title}")
                self.assertIn(f"Role: {role}", markup)
                self.assertIn("Outcome:", markup)
                self.assertNotIn("__", markup)

    def test_esoma_frontends_use_html_css_and_javascript_logo_assets(self):
        projects = section_markup("projects")
        cards = [card for card in re.findall(r'<article\b[\s\S]*?</article>', projects) if 'class="project-video-slot"' in card]
        self.assertEqual(len(cards), 4)
        expected = {
            ("images/logos/HTML5.svg", "HTML5"),
            ("images/logos/CSS3.svg", "CSS3"),
            ("images/logos/Node.js.svg", "JavaScript"),
        }

        for index, card in enumerate(cards[:3]):
            with self.subTest(frontend_card=index + 1):
                tags = re.search(r'<div class="project-tags">([\s\S]*?)</div>', card)
                self.assertIsNotNone(tags)
                logos = set(re.findall(
                    r'<img\b(?=[^>]*src="([^"]+)")(?=[^>]*alt="([^"]+)")[^>]*>',
                    tags.group(1),
                ))
                self.assertEqual(logos, expected)

    def test_system_admin_panel_uses_html_css_javascript_and_php_logo_assets(self):
        projects = section_markup("projects")
        cards = re.findall(r'<article\b[\s\S]*?</article>', projects)
        card = next((item for item in cards if "System Admin Panel" in item), None)
        self.assertIsNotNone(card)
        tags = re.search(r'<div class="project-tags">([\s\S]*?)</div>', card)
        self.assertIsNotNone(tags)
        logos = set(re.findall(
            r'<img\b(?=[^>]*src="([^"]+)")(?=[^>]*alt="([^"]+)")[^>]*>',
            tags.group(1),
        ))
        self.assertEqual(logos, {
            ("images/logos/HTML5.svg", "HTML5"),
            ("images/logos/CSS3.svg", "CSS3"),
            ("images/logos/Node.js.svg", "JavaScript"),
            ("images/logos/PHP.svg", "PHP"),
        })

    def test_user_visible_copy_has_no_em_dash_character(self):
        em_dash = chr(0x2014)
        visible_sources = {
            "home page": HTML,
            "rotating tagline": SCRIPT,
            "skills showcase": (ROOT / "skills-showcase.html").read_text(encoding="utf-8"),
        }
        for source_name, source in visible_sources.items():
            with self.subTest(source=source_name):
                self.assertNotIn(em_dash, source)

    def test_projects_anchor_has_clearance_below_the_fixed_navigation(self):
        projects_css = re.search(r"#projects\s*\{([^}]*)\}", CSS, re.DOTALL)
        self.assertIsNotNone(projects_css, "The Projects anchor needs its own scroll offset")
        self.assertRegex(projects_css.group(1), r"scroll-margin-top\s*:\s*86px\s*;")

    def test_first_four_project_cards_have_accessible_video_slots_without_loading_missing_files(self):
        projects = section_markup("projects")
        grid = re.search(r'<div class="projects-grid">([\s\S]*?)</section>', projects)
        cards = [card for card in re.findall(r'<article\b[\s\S]*?</article>', grid.group(1)) if 'class="project-video-slot"' in card]
        self.assertEqual(len(cards), 4)
        expected_sources = [
            "videos/esoma-teacher.mp4",
            "videos/esoma-school-admin.mp4",
            "videos/esoma-parent.mp4",
            "videos/system-admin-panel.mp4",
        ]
        for card, source in zip(cards, expected_sources):
            with self.subTest(source=source):
                video = re.search(r'<video\b([^>]*)>', card)
                self.assertIsNotNone(video, "Each of the first four cards needs video support")
                self.assertIn("controls", video.group(1))
                self.assertIn('preload="none"', video.group(1))
                self.assertIn(f'data-video-src="{source}"', video.group(1))
                self.assertRegex(video.group(1), r'aria-label="[^"]+"')
                self.assertNotRegex(video.group(1), r'\s+src\s*=')
        self.assertNotIn("project-card--text-only", " ".join(cards))
        self.assertNotRegex(CSS, r"\.project-card--text-only\b")
        projects_css = CSS[CSS.index(" .projects-grid {"):]
        card_rule = re.search(r"\.project-card\s*\{([^}]*)\}", projects_css, re.DOTALL)
        self.assertRegex(card_rule.group(1), r"min-height\s*:\s*400px\s*;")

    def test_video_slot_script_loads_media_only_after_a_real_asset_is_available(self):
        self.assertIn("data-video-src", SCRIPT)
        self.assertIn("HEAD", SCRIPT)
        self.assertIn("video.load()", SCRIPT)

    def test_contact_wheel_shows_discord_without_a_placeholder_profile_url(self):
        contact = section_markup("contact")
        self.assertIn('aria-label="Discord link coming soon"', contact)
        self.assertIn("<svg", contact)
        self.assertNotIn('aria-label="Facebook"', contact)
        self.assertNotRegex(contact, r'<a\b[^>]*href="[^"]*discord[^"]*"')

    def test_contact_wheel_replaces_stack_overflow_with_an_sms_link(self):
        contact = section_markup("contact")
        self.assertIn('href="sms:"', contact)
        self.assertIn('aria-label="SMS"', contact)
        self.assertNotIn('aria-label="Stack Overflow"', contact)
        self.assertNotIn(">SO</span>", contact)

    def test_soda_amount_dialog_does_not_claim_payment_is_enabled(self):
        nav = re.search(r'<nav\b[\s\S]*?</nav>', HTML).group(0)
        self.assertRegex(nav, r'<button\b(?=[^>]*aria-label="Buy me soda")(?=[^>]*class="[^"]*soda-can[^"]*")[^>]*>')
        self.assertIn('aria-haspopup="dialog"', nav)
        dialog = re.search(r'<dialog\b[\s\S]*?</dialog>', HTML)
        self.assertIsNotNone(dialog)
        dialog_markup = dialog.group(0)
        self.assertIn('aria-labelledby="soda-dialog-title"', dialog_markup)
        self.assertRegex(dialog_markup, r'class="[^"]*project-card[^"]*"')
        self.assertIn('id="soda-amount"', dialog.group(0))
        self.assertIn('for="soda-amount">Amount (KSh)</label>', dialog.group(0))
        self.assertIn("Choose an amount, then send it via M-Pesa.", dialog_markup)
        self.assertIn("Manual M-Pesa only. This site cannot initiate payment; Safaricom Daraja later.", dialog_markup)
        self.assertIn("M-Pesa", dialog.group(0))
        self.assertIn("0725220846", dialog.group(0))
        self.assertRegex(dialog_markup, r'class="[^"]*soda-copy-button[^"]*"')
        self.assertIn('aria-live="polite"', dialog.group(0))
        self.assertIn("navigator.clipboard.writeText", SCRIPT)
        self.assertIn("Safaricom Daraja", dialog.group(0))
        self.assertIn("Safaricom Daraja later", dialog_markup)
        self.assertRegex(dialog.group(0), r"(?i)(will not initiate|cannot initiate) payment")
        self.assertNotRegex(dialog.group(0), r"(?i)(pay now|stk push|payment confirmation enabled)")
        self.assertIn("dialog.showModal()", SCRIPT)
        self.assertIn("dialog.close()", SCRIPT)

    def test_soda_dialog_actions_use_shared_project_link_styles_and_stack_on_mobile(self):
        dialog = re.search(r'<dialog\b[\s\S]*?</dialog>', HTML).group(0)
        self.assertEqual(len(re.findall(r'class="[^"]*project-link[^"]*"', dialog)), 3)
        dialog_css = re.search(r"\.soda-dialog\s*\{([^}]*)\}", CSS, re.DOTALL).group(1)
        for property_name in ("border", "border-radius", "background", "box-shadow"):
            self.assertNotRegex(dialog_css, rf"{property_name}\s*:")
        dialog_css_tail = CSS[CSS.index(".soda-dialog {"):]
        mobile_css = re.search(r"@media\s*\(max-width:\s*480px\)\s*\{([\s\S]*?)\n\}", dialog_css_tail).group(1)
        self.assertRegex(mobile_css, r"\.soda-number-row\s*\{[^}]*flex-direction\s*:\s*column")
        self.assertRegex(mobile_css, r"\.soda-copy-button\s*,\s*\.soda-dialog-done\s*\{[^}]*width\s*:\s*100%")
        self.assertRegex(mobile_css, r"\.soda-dialog-done\s*\{[^}]*width\s*:\s*100%")

    def test_skill_tab_order_matches_panel_order(self):
        skills = section_markup("skills")
        tab_targets = re.findall(r'data-skill-target="([^"]+)"', skills)
        panel_targets = re.findall(r'data-skill-panel="([^"]+)"', skills)
        self.assertEqual(tab_targets, panel_targets)

    def test_approach_section_and_navigation_links_are_removed(self):
        self.assertNotRegex(HTML, r'<section\b[^>]*\bid=["\']approach["\']')
        self.assertNotIn('href="#approach"', HTML)
        self.assertNotIn("My Approach", HTML)
        self.assertNotIn("approach", CSS.lower())

    def test_animation_category_uses_the_shared_skills_grid_and_contains_logos_only(self):
        skills = section_markup("skills")
        tab_targets = re.findall(r'data-skill-target="([^"]+)"', skills)
        design_index = tab_targets.index("design")
        self.assertEqual(tab_targets[design_index + 1], "animation")
        self.assertIn('data-skill-panel="animation"', skills)
        animation_panel = skill_panel_markup("animation", "tools")
        self.assertIn('class="skills-grid"', animation_panel)
        self.assertIn('class="skill-item"', animation_panel)
        self.assertNotIn("animation-tool-groups", animation_panel)
        self.assertNotIn("motion-copy", animation_panel)
        self.assertNotIn("3D &amp; Motion", animation_panel)
        self.assertIn("Blender", animation_panel)
        self.assertNotIn('id="motion"', HTML)

    def test_removed_approach_and_animation_copy_is_absent(self):
        self.assertNotIn("I start by understanding the goal", HTML)
        self.assertNotIn("form, light, materials and movement", HTML)
        for unwanted in (
            "THOUGHTFUL BY DESIGN",
            "DIMENSION, LIGHT &amp; MOVEMENT",
            "BLENDER · 3D STUDIES",
            "3D MOTION STUDY",
            "01 / FORM",
            "X&nbsp; / &nbsp;Y",
            "A considered idea. A clear visual system. Motion with meaning.",
        ):
            self.assertNotIn(unwanted, HTML)

    def test_design_and_animation_tools_are_grouped_under_their_skill_categories(self):
        design_panel = skill_panel_markup("design", "animation")
        animation_panel = skill_panel_markup("animation", "tools")
        tools_panel = section_markup("skills").split('data-skill-panel="tools"', 1)[1]
        for tool in ("Figma", "Canva", "GIMP", "Adobe Creative Cloud"):
            self.assertIn(tool, design_panel, f"{tool} should be listed in Graphic Design")
            self.assertNotIn(tool, tools_panel, f"{tool} should not be listed in Tools")
        for tool in ("Blender", "CapCut"):
            self.assertIn(tool, animation_panel, f"{tool} should be listed in Animation")
            self.assertNotIn(tool, design_panel, f"{tool} should not be listed in Graphic Design")
        for tool in ("Git", "Docker", "AWS"):
            self.assertIn(tool, tools_panel)

    def test_requested_tools_are_grouped_under_clear_skill_categories(self):
        skills = section_markup("skills")
        frontend_panel = skill_panel_markup("frontend", "backend")
        backend_panel = skill_panel_markup("backend", "ai")
        design_panel = skill_panel_markup("design", "animation")
        tools_panel = skills.split('data-skill-panel="tools"', 1)[1]

        self.assertIn('src="images/logos/wordpress-icon-alt.svg"', frontend_panel)
        self.assertIn("WordPress", frontend_panel)

        self.assertIn("Databases", backend_panel)
        self.assertIn('src="images/logos/supabase.svg"', backend_panel)
        self.assertIn("Supabase", backend_panel)
        self.assertIn("MongoDB", backend_panel)
        self.assertIn("MySQL", backend_panel)

        self.assertIn('src="images/logos/adobe-xd.svg"', design_panel)
        self.assertIn("Adobe XD", design_panel)
        self.assertIn('src="images/logos/adobe-indesign.svg"', design_panel)
        self.assertIn("InDesign", design_panel)

        vscode_index = tools_panel.index('<p class="skill-name">Visual Studio Code</p>')
        intellij_index = tools_panel.index('<p class="skill-name">IntelliJ IDEA</p>')
        self.assertEqual(
            tools_panel[vscode_index:intellij_index].count('class="skill-name"'), 1,
            "IntelliJ IDEA should be the next skill card after Visual Studio Code",
        )
        self.assertIn('src="images/logos/intellij-idea.svg"', tools_panel)
        self.assertIn('src="images/logos/antigravity.svg"', tools_panel)
        self.assertIn("Antigravity", tools_panel)

        planning_heading = tools_panel.index("Planning &amp; knowledge")
        notion_index = tools_panel.index("Notion")
        self.assertLess(planning_heading, notion_index)
        self.assertIn('src="images/logos/notion-icon.svg"', tools_panel)

    def test_ai_category_lists_all_available_ai_logos(self):
        skills = section_markup("skills")
        targets = re.findall(r'data-skill-target="([^"]+)"', skills)
        self.assertIn("ai", targets)
        ai_panel = skill_panel_markup("ai", "design")
        for label, logo_path in (
            ("Codex", "images/logos/ai/codex.svg"),
            ("GitHub Copilot", "images/logos/ai/githubcopilot.svg"),
            ("Gemini", "images/logos/ai/gemini-color.svg"),
            ("Claude Code", "images/logos/ai/claudecode-color.svg"),
            ("Z.ai", "images/logos/ai/zai.svg"),
            ("Kimi", "images/logos/ai/kimi-color.svg"),
            ("PyTorch", "images/logos/PyTorch.svg"),
            ("TensorFlow", "images/logos/TensorFlow.svg"),
            ("scikit-learn", "images/logos/scikit-learn.svg"),
            ("NumPy", "images/logos/NumPy.svg"),
            ("Higgsfield", "images/logos/Higgsfield.png"),
        ):
            self.assertIn(label, ai_panel)
            self.assertIn(f'src="{logo_path}"', ai_panel)

    def test_ai_category_prioritizes_named_assistants_and_groups_ml_libraries_separately(self):
        ai_panel = skill_panel_markup("ai", "design")
        self.assertIn("AI assistants &amp; coding tools", ai_panel)
        for assistant in ("GitHub Copilot", "Gemini", "Claude Code", "Z.ai", "Kimi", "Codex"):
            self.assertIn(assistant, ai_panel)
        self.assertIn('class="skills-grid" aria-label="AI assistants and coding tools"', ai_panel)
        self.assertGreaterEqual(ai_panel.count('class="skill-item"'), 6)
        self.assertNotIn("ai-assistant-board", ai_panel)
        self.assertNotIn("ai-tool-index", ai_panel)
        self.assertNotIn("ChatGPT", ai_panel)
        self.assertIn("ML &amp; data libraries", ai_panel)
        for library in ("PyTorch", "TensorFlow", "scikit-learn", "NumPy"):
            self.assertIn(library, ai_panel)
        self.assertIn("Higgsfield", ai_panel)

    def test_graphic_design_panel_omits_the_two_removed_intro_lines(self):
        design_panel = skill_panel_markup("design", "animation")
        self.assertNotIn("A visual toolkit for shaping clear, distinctive work", design_panel)
        self.assertNotIn("Concept, craft, and polish", design_panel)

    def test_graphic_design_tab_uses_shared_tab_styling_without_a_doodle(self):
        skills = section_markup("skills")
        design_tab = re.search(r'<button\b(?=[^>]*data-skill-target="design")[^>]*>(.*?)</button>', skills, re.DOTALL)
        self.assertIsNotNone(design_tab)
        self.assertEqual(re.sub(r"<[^>]+>", "", design_tab.group(1)).strip(), "Graphic Design")
        self.assertNotIn("design-tab-doodle", design_tab.group(1))
        self.assertNotIn("designDoodleDraw", CSS)

    def test_animation_category_uses_real_animation_and_game_tool_logos(self):
        animation_panel = skill_panel_markup("animation", "tools")
        for label, logo_path in (
            ("Blender", "images/logos/Blender.png"),
            ("Higgsfield", "images/logos/Higgsfield.png"),
            ("CapCut", "images/cap-cut-com-logo.webp"),
            ("Three.js", "images/logos/Three.js.svg"),
            ("Babylon.js", "images/logos/babylonjs.png"),
        ):
            self.assertIn(label, animation_panel)
            self.assertIn(f'src="{logo_path}"', animation_panel)

    def test_graphic_design_panel_is_composed_from_real_tool_logos(self):
        design_panel = skill_panel_markup("design", "animation")
        for label, logo_path in (
            ("Figma", "images/logos/Figma.svg"),
            ("Canva", "images/logos/Canva.svg"),
            ("GIMP", "images/logos/GIMP.svg"),
            ("Adobe Creative Cloud", "images/adobe-com-brandmark.svg"),
        ):
            self.assertIn(label, design_panel)
            self.assertIn(f'src="{logo_path}"', design_panel)
        self.assertNotIn("skill-icon-badge", design_panel)
        self.assertIn("Photoshop", design_panel)
        self.assertIn("Illustrator", design_panel)
        self.assertIn("InDesign", design_panel)

    def test_graphic_design_tools_use_an_editorial_canvas_instead_of_a_tile_grid(self):
        design_panel = skill_panel_markup("design", "animation")
        self.assertIn('class="design-tool-canvas"', design_panel)
        self.assertIn('class="design-tool-mark design-tool-mark-figma"', design_panel)
        self.assertNotIn("design-logo-grid", design_panel)
        self.assertNotIn("design-logo-tile", design_panel)

    def test_graphic_design_tab_has_the_standard_text_label(self):
        skills = section_markup("skills")
        design_tab = re.search(r'<button\b(?=[^>]*data-skill-target="design")[^>]*>(.*?)</button>', skills, re.DOTALL)
        self.assertIsNotNone(design_tab)
        self.assertEqual(re.sub(r"<[^>]+>", "", design_tab.group(1)).strip(), "Graphic Design")
        self.assertNotIn("design-tab-doodle", design_tab.group(1))

    def test_approach_design_study_is_no_longer_rendered(self):
        self.assertNotIn('id="approach"', HTML)
        self.assertNotIn("approach-art-piece", HTML)
        self.assertNotIn('aria-label="Selected graphic design studies"', HTML)

    def test_graphic_design_skill_refinement_inherits_the_site_font(self):
        design_styles = CSS[CSS.index(".design-toolboard {"):CSS.index(".design-grid {")]
        self.assertNotIn("font-family", design_styles)

    def test_tools_panel_includes_the_existing_ide_logos(self):
        tools_panel = section_markup("skills").split('data-skill-panel="tools"', 1)[1]
        for label, logo_path in (
            ("Visual Studio Code", "images/logos/Visual Studio Code (VS Code).svg"),
            ("GitHub Codespaces", "images/logos/GitHub Codespaces.svg"),
            ("CodePen", "images/logos/CodePen.svg"),
        ):
            self.assertIn(label, tools_panel)
            self.assertIn(f'src="{logo_path}"', tools_panel)

    def test_skill_logo_paths_resolve_to_local_assets(self):
        skills = section_markup("skills")
        for logo_path in re.findall(r'<img\b[^>]*src="(images/[^\"]+)"', skills):
            with self.subTest(logo=logo_path):
                self.assertTrue((ROOT / logo_path).is_file(), f"Missing local skill logo: {logo_path}")

    def test_hero_portrait_has_a_decorative_abstract_shape_behind_the_photo(self):
        hero = section_markup("home")
        self.assertIn('<div class="profile-container">', hero)
        self.assertRegex(
            CSS,
            r"\.profile-container::before\s*,\s*\.profile-container::after\s*\{[^}]*content\s*:\s*[\"']{2}",
        )
        backdrop_rule = re.search(r"\.profile-container::before\s*\{([^}]*)\}", CSS, re.DOTALL)
        self.assertIsNotNone(backdrop_rule)
        self.assertRegex(backdrop_rule.group(1), r"clip-path\s*:\s*polygon\(")
        self.assertRegex(backdrop_rule.group(1), r"opacity\s*:\s*\.9\s*;")
        profile_image_rules = re.findall(r"\.profile-img\s*\{([^}]*)\}", CSS, re.DOTALL)
        self.assertTrue(
            any(
                re.search(r"position\s*:\s*relative\s*;", rule)
                and re.search(r"z-index\s*:\s*1\s*;", rule)
                for rule in profile_image_rules
            )
        )
        self.assertNotIn("#725a16", CSS)

    def test_cv_download_uses_the_requested_real_pdf_filename(self):
        contact = section_markup("contact")
        self.assertRegex(
            contact,
            r'<a\b[^>]*href="JANE%20N\.%20WAMBUGU\.pdf"[^>]*download="JANE N\. WAMBUGU\.pdf"',
        )
        pdf_path = ROOT / "JANE N. WAMBUGU.pdf"
        self.assertTrue(pdf_path.is_file(), "The CV download PDF must be present in the repository root")
        self.assertEqual(pdf_path.read_bytes()[:5], b"%PDF-", "The CV download must be a real PDF file")

    def test_design_promo_and_inquiry_form_are_removed_but_gallery_and_contact_remain(self):
        self.assertNotIn("Featured Design Work", HTML)
        self.assertNotIn("Explore the graphic design gallery", HTML)
        self.assertNotIn('id="clientInquiryForm"', HTML)
        self.assertIn('data-project-category="design"', HTML)
        contact = section_markup("contact")
        self.assertIn('href="mailto:jane@miraditechtribe.com"', contact)

    def test_graphic_design_work_uses_one_card_per_category(self):
        projects = section_markup("projects")
        cards = re.findall(r'<article\b(?=[^>]*class="[^"]*design-category-card[^"]*")[\s\S]*?</article>', projects)
        self.assertEqual(len(cards), 3)
        category_titles = [re.search(r'<h3\b(?=[^>]*class="project-title")[^>]*>([^<]+)</h3>', card).group(1) for card in cards]
        self.assertEqual(category_titles, ["Business Cards", "Posters", "Ads"])
        self.assertTrue(all('data-project-category="design"' in card for card in cards))
        self.assertNotIn("design-gallery-card", projects)

    def test_business_card_category_has_one_accessible_swipeable_gallery_of_real_canva_exports(self):
        projects = section_markup("projects")
        card = re.search(r'<article\b(?=[^>]*data-design-category="business-cards")[\s\S]*?</article>', projects)
        self.assertIsNotNone(card)
        card = card.group(0)
        slides = re.findall(r'<a\b(?=[^>]*class="[^"]*design-carousel-slide[^"]*")[^>]*>[\s\S]*?</a>', card)
        expected_designs = {
            "images/business-cards/business-card-green-rose.png": "https://www.canva.com/d/qkt1vBnc9AHro5c",
            "images/business-cards/business-card-emerald.png": "https://www.canva.com/d/HurI4Xvxv-PFfiE",
            "images/business-cards/business-card-black-orange.png": "https://www.canva.com/d/AyNbEkwCl2suxkh",
        }
        self.assertEqual(len(slides), len(expected_designs))
        self.assertIn('role="region"', card)
        self.assertIn('aria-roledescription="carousel"', card)
        self.assertIn('tabindex="0"', card)
        self.assertIn('data-carousel-step="-1"', card)
        self.assertIn('data-carousel-step="1"', card)
        track_rule = re.search(r"\.design-carousel-track\s*\{([^}]*)\}", CSS, re.DOTALL)
        self.assertIsNotNone(track_rule)
        self.assertRegex(track_rule.group(1), r"overflow-x\s*:\s*auto\s*;")
        self.assertRegex(track_rule.group(1), r"scroll-snap-type\s*:\s*x\s+mandatory\s*;")
        self.assertIn("scrollBy(", SCRIPT)
        self.assertIn("initDesignCarousels();", SCRIPT)
        self.assertIn("prefers-reduced-motion", SCRIPT)
        for image_path, canva_url in expected_designs.items():
            with self.subTest(image=image_path):
                self.assertTrue((ROOT / image_path).is_file(), f"Missing Canva export: {image_path}")
                slide = next((item for item in slides if image_path in item), None)
                self.assertIsNotNone(slide, f"Missing slide for {image_path}")
                self.assertIn(f'href="{canva_url}"', slide)
                self.assertIn('target="_blank"', slide)
                self.assertIn('rel="noopener noreferrer"', slide)
                self.assertRegex(slide, r'<img\b[^>]*alt="[^"]+"')

    def test_posters_and_ads_categories_show_honest_artwork_placeholders(self):
        projects = section_markup("projects")
        self.assertRegex(projects, r'data-design-category="posters"[\s\S]*?Poster artwork placeholder')
        self.assertRegex(projects, r'data-design-category="ads"[\s\S]*?Advertisement artwork placeholder')

    def test_poster_and_ad_placeholders_match_project_media_slot_geometry(self):
        placeholder_rule = re.search(r"\.design-gallery-placeholder\s*\{([^}]*)\}", CSS, re.DOTALL)
        self.assertIsNotNone(placeholder_rule, "Poster and Ad cards need a shared media placeholder rule")
        self.assertRegex(placeholder_rule.group(1), r"min-height\s*:\s*200px\s*;")

    def test_design_carousel_controls_are_labelled_and_support_reduced_motion(self):
        projects = section_markup("projects")
        self.assertRegex(projects, r'<button\b[^>]*aria-label="Previous Business Cards designs"')
        self.assertRegex(projects, r'<button\b[^>]*aria-label="Next Business Cards designs"')
        self.assertIn("prefers-reduced-motion", CSS)
        self.assertIn("design-carousel-control", CSS)

    def test_miradi_tech_tribe_project_uses_the_local_logo_image(self):
        projects = section_markup("projects")
        logo_image = re.search(
            r'<img\b(?=[^>]*src="images/logo\.png")(?=[^>]*alt="Miradi Tech Tribe logo")[^>]*>',
            projects,
        )
        self.assertIsNotNone(logo_image, "Miradi Tech Tribe must use its local logo asset")
        self.assertTrue((ROOT / "images/logo.png").is_file())

    def test_removed_approach_and_animation_styles_are_absent(self):
        self.assertIn("@media (prefers-reduced-motion: reduce)", CSS)
        for obsolete_selector in (".approach", ".motion-showcase", ".motion-tools", ".animation-tool-groups"):
            self.assertNotIn(obsolete_selector, CSS)

    def test_existing_navigation_and_skills_and_project_initializers_remain_enabled(self):
        initializer = SCRIPT.split("function initializeApp() {", 1)[1].split("\n  }", 1)[0]
        self.assertIn("initSmoothScrolling();", initializer)
        self.assertIn("initSkillsTabs();", initializer)
        self.assertIn("initSodaDialog();", initializer)
        self.assertEqual(initializer.count("initProjectFilters();"), 1)
        self.assertNotIn("initContactLinks();", initializer)



if __name__ == "__main__":
    unittest.main()
