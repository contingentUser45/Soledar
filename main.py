"""
Receipt Scanner - Main Application
A Kivy-based Android app for scanning receipts and extracting financial information
"""
print("DEBUG: LOADING MAIN.PY PREMIUM VERSION")

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.camera import Camera
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.metrics import dp
from kivy.clock import Clock
from kivy.utils import get_color_from_hex
import threading
import os
from datetime import datetime

from ocr_processor import OCRProcessor
from receipt_parser import ReceiptParser

# --- Theme Configuration ---
COLORS = {
    'bg': get_color_from_hex('#F0F2F5'),        # Light Gray-Blue Background
    'card_bg': get_color_from_hex('#FFFFFF'),   # White Card
    'primary': get_color_from_hex('#1A202C'),   # Dark Slate Text
    'secondary': get_color_from_hex('#718096'), # Slate Gray Text
    'accent': get_color_from_hex('#3182CE'),    # Bright Blue
    'success': get_color_from_hex('#38A169'),   # Green
    'divider': get_color_from_hex('#E2E8F0'),   # Light Gray
    'surface': get_color_from_hex('#EDF2F7'),   # Input Backgrounds
}

class RoundedButton(Button):
    """Custom Button with rounded corners"""
    def __init__(self, **kwargs):
        self.bg_color = kwargs.pop('bg_color', COLORS['accent'])
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0,0,0,0)  # Transparent, we draw manually
        self.font_size = dp(18)
        self.bold = True
        self.color = (1, 1, 1, 1)
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *args):
        if not self.canvas: return
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.bg_color)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(10)])

class Card(BoxLayout):
    """A white card container with rounded corners and shadow-like border"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.padding = dp(20)
        self.spacing = dp(10)
        self.orientation = 'vertical'
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *args):
        if not self.canvas: return
        self.canvas.before.clear()
        with self.canvas.before:
            # Shadow/Border effect
            Color(0.9, 0.9, 0.9, 1)
            RoundedRectangle(pos=(self.x + dp(2), self.y - dp(2)), size=self.size, radius=[dp(15)])
            # Main Card
            Color(*COLORS['card_bg'])
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(15)])

class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'home'
        
        # Background
        with self.canvas.before:
            Color(*COLORS['bg'])
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_bg, pos=self._update_bg)

        # Main Layout
        root = BoxLayout(orientation='vertical', padding=dp(30), spacing=dp(20))
        
        # Header Section (Centered)
        header = BoxLayout(orientation='vertical', size_hint_y=0.4, spacing=dp(5))
        
        title = Label(
            text='Receipt Scanner',
            font_size=dp(36),
            color=COLORS['primary'],
            bold=True,
            halign='center',
            valign='bottom'
        )
        subtitle = Label(
            text='Smart Financial Extraction',
            font_size=dp(16),
            color=COLORS['secondary'],
            halign='center',
            valign='top'
        )
        
        header.add_widget(title)
        header.add_widget(subtitle)
        root.add_widget(header)

        # Actions Section
        actions = BoxLayout(orientation='vertical', size_hint_y=0.4, spacing=dp(20))
        
        cam_btn = RoundedButton(
            text='📷  Scope New Receipt',
            size_hint_y=None,
            height=dp(60),
            bg_color=COLORS['accent']
        )
        cam_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'camera'))
        
        upload_btn = RoundedButton(
            text='📁  Upload Image',
            size_hint_y=None,
            height=dp(60),
            bg_color=COLORS['secondary']
        )
        upload_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'upload'))

        actions.add_widget(cam_btn)
        actions.add_widget(upload_btn)
        root.add_widget(actions)
        
        # Footer spacer
        root.add_widget(Label(size_hint_y=0.2))
        
        self.add_widget(root)

    def _update_bg(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

class CameraScreen(Screen):
    """Screen for capturing receipt photos"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'camera'
        layout = BoxLayout(orientation='vertical')
        
        self.camera = Camera(play=True, resolution=(640, 480))
        layout.add_widget(self.camera)
        
        controls = BoxLayout(size_hint_y=None, height=dp(100), padding=dp(20), spacing=dp(20))
        with controls.canvas.before:
            Color(*COLORS['bg'])
            Rectangle(pos=controls.pos, size=controls.size)
            
        back_btn = RoundedButton(
            text='Back',
            size_hint_x=0.3, 
            bg_color=COLORS['secondary']
        )
        back_btn.bind(on_press=self.go_back)
        
        cap_btn = RoundedButton(
            text='Capture',
            size_hint_x=0.7,
            bg_color=COLORS['accent']
        )
        cap_btn.bind(on_press=self.capture)
        
        controls.add_widget(back_btn)
        controls.add_widget(cap_btn)
        layout.add_widget(controls)
        self.add_widget(layout)
    
    def go_back(self, *args):
        self.camera.play = False
        self.manager.current = 'home'
    
    def on_enter(self):
        self.camera.play = True
        
    def on_leave(self):
        self.camera.play = False
        
    def capture(self, *args):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'receipt_{timestamp}.png'
        if not os.path.exists('receipts'): os.makedirs('receipts')
        filepath = os.path.join('receipts', filename)
        self.camera.export_to_png(filepath)
        self.manager.get_screen('results').process_receipt(filepath)
        self.manager.current = 'results'

class UploadScreen(Screen):
    """Screen for uploading existing receipts"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'upload'
        
        layout = BoxLayout(orientation='vertical')
        
        # Top Bar
        top_bar = BoxLayout(size_hint_y=None, height=dp(60), padding=dp(10))
        with top_bar.canvas.before:
            Color(*COLORS['primary'])
            Rectangle(pos=top_bar.pos, size=top_bar.size)
            
        back_btn = Button(
            text='< Back', 
            size_hint_x=None, 
            width=dp(80),
            background_color=(0,0,0,0),
            bold=True
        )
        back_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'home'))
        top_bar.add_widget(back_btn)
        top_bar.add_widget(Label(text="Select Receipt", bold=True, font_size=dp(18)))
        layout.add_widget(top_bar)
        
        # File Area
        file_area = BoxLayout(padding=dp(10))
        with file_area.canvas.before:
            Color(0.15, 0.15, 0.18, 1) # Dark background for file list contrast
            self.file_area_rect = Rectangle(pos=file_area.pos, size=file_area.size)
        file_area.bind(pos=lambda i,p: setattr(self.file_area_rect, 'pos', p),
                       size=lambda i,s: setattr(self.file_area_rect, 'size', s))
        
        self.file_chooser = FileChooserIconView(filters=['*.png', '*.jpg', '*.jpeg'])
        file_area.add_widget(self.file_chooser)
        layout.add_widget(file_area)
        
        # Bottom Bar
        bottom = BoxLayout(size_hint_y=None, height=dp(80), padding=dp(15))
        with bottom.canvas.before:
            Color(*COLORS['bg'])
            self.bottom_rect = Rectangle(pos=bottom.pos, size=bottom.size)
        bottom.bind(pos=lambda i,p: setattr(self.bottom_rect, 'pos', p),
                    size=lambda i,s: setattr(self.bottom_rect, 'size', s))
            
        process_btn = RoundedButton(text='Analyze Receipt ✨', bg_color=COLORS['success'])
        process_btn.bind(on_press=self.process_selected)
        bottom.add_widget(process_btn)
        layout.add_widget(bottom)
        
        self.add_widget(layout)

    def process_selected(self, *args):
        if self.file_chooser.selection:
            self.manager.get_screen('results').process_receipt(self.file_chooser.selection[0])
            self.manager.current = 'results'

class ResultsScreen(Screen):
    """Refined Results Screen with Card Layout"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'results'
        self.ocr_processor = OCRProcessor()
        self.receipt_parser = ReceiptParser()
        
        # Background
        with self.canvas.before:
            Color(*COLORS['bg'])
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_bg, pos=self._update_bg)
        
        # Main Layout (ScrollView)
        self.scroll = ScrollView()
        self.container = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(25), size_hint_y=None)
        self.container.bind(minimum_height=self.container.setter('height'))
        
        self.scroll.add_widget(self.container)
        self.add_widget(self.scroll)

    def _update_bg(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def process_receipt(self, image_path):
        self.container.clear_widgets()
        
        # Loading UI
        loading_label = Label(
            text="Scanning Receipt...\nAnalyzing Geometry...",
            color=COLORS['secondary'],
            font_size=dp(18),
            halign='center',
            size_hint_y=None,
            height=dp(200)
        )
        self.container.add_widget(loading_label)
        
        # Threaded Processing
        threading.Thread(target=self._worker, args=(image_path,), daemon=True).start()

    def _worker(self, image_path):
        try:
            text = self.ocr_processor.extract_text(image_path)
            data = self.receipt_parser.parse_receipt(text)
            Clock.schedule_once(lambda dt: self._render_results(text, data))
        except Exception as e:
            Clock.schedule_once(lambda dt: self._render_error(str(e)))

    def _render_results(self, raw_text, data):
        self.container.clear_widgets()
        
        # --- HEADER ---
        header = BoxLayout(size_hint_y=None, height=dp(60))
        btn_back = Button(
            text='< Back', 
            color=COLORS['accent'],
            background_normal='',
            background_color=(0,0,0,0),
            size_hint_x=None,
            width=dp(80),
            bold=True
        )
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'home'))
        header.add_widget(btn_back)
        header.add_widget(Label(text="Receipt Details", color=COLORS['primary'], bold=True, font_size=dp(20)))
        header.add_widget(Label(size_hint_x=None, width=dp(80))) # Balance spacing
        self.container.add_widget(header)
        
        # --- RECEIPT CARD ---
        card = Card(size_hint_y=None)
        
        # 1. Store Name
        store_name = data.get('store_name') or "Unknown Merchant"
        card.add_widget(Label(
            text=store_name,
            color=COLORS['primary'],
            font_size=dp(28),
            bold=True,
            size_hint_y=None,
            height=dp(50),
            halign='center'
        ))
        
        # Divider
        div = BoxLayout(size_hint_y=None, height=dp(20))
        with div.canvas:
            Color(*COLORS['divider'])
            Rectangle(pos=(div.x + dp(20), div.center_y), size=(self.width - dp(80), dp(2)))
        div.bind(pos=lambda i,p: setattr(i.canvas.children[2], 'pos', (p[0]+dp(20), p[1]+dp(10))),
                 size=lambda i,s: setattr(i.canvas.children[2], 'size', (s[0]-dp(80), dp(2))))
        card.add_widget(div)
        
        # 2. Key/Value Data Grid
        grid = GridLayout(cols=2, spacing=dp(15), size_hint_y=None, padding=[dp(10), dp(20)])
        grid.bind(minimum_height=grid.setter('height'))
        
        def add_row(key, value, is_total=False):
            key_lbl = Label(
                text=key,
                color=COLORS['secondary'] if not is_total else COLORS['primary'],
                font_size=dp(16) if not is_total else dp(20),
                bold=is_total,
                text_size=(None, None),
                halign='left',
                size_hint_y=None,
                height=dp(30)
            )
            val_lbl = Label(
                text=value or "---",
                color=COLORS['primary'],
                font_size=dp(18) if not is_total else dp(24),
                bold=is_total,
                halign='right',
                size_hint_y=None,
                height=dp(30)
            )
            # Text align trick
            key_lbl.bind(size=lambda s, w: setattr(s, 'text_size', w))
            val_lbl.bind(size=lambda s, w: setattr(s, 'text_size', w))
            
            grid.add_widget(key_lbl)
            grid.add_widget(val_lbl)

        add_row("Date", datetime.now().strftime("%b %d, %Y"))
        add_row("Subtotal", data.get('subtotal'))
        add_row("Tax", data.get('tax'))
        card.add_widget(grid)
        
        # Divider
        div2 = BoxLayout(size_hint_y=None, height=dp(20))
        with div2.canvas:
            Color(*COLORS['divider'])
            Rectangle(pos=(div2.x, div2.center_y), size=(self.width, dp(2)))
        card.add_widget(div2)
        
        # Total Row (Separate container for impact)
        total_box = BoxLayout(size_hint_y=None, height=dp(60), padding=[dp(10), 0])
        total_label = Label(text="TOTAL", color=COLORS['primary'], bold=True, font_size=dp(20), size_hint_x=0.4, halign='left')
        total_value = Label(text=data.get('total') or "$0.00", color=COLORS['accent'], bold=True, font_size=dp(32), size_hint_x=0.6, halign='right')
        total_label.bind(size=lambda s, w: setattr(s, 'text_size', w))
        total_value.bind(size=lambda s, w: setattr(s, 'text_size', w))
        
        total_box.add_widget(total_label)
        total_box.add_widget(total_value)
        card.add_widget(total_box)
        
        # Resize card to fit content
        card.height = dp(280) # Minimum base height
        self.container.add_widget(card)
        
        # --- RAW TEXT PREVIEW ---
        self.container.add_widget(Label(text="Raw Text Debug", color=COLORS['secondary'], size_hint_y=None, height=dp(40), font_size=dp(14)))
        
        raw_box = BoxLayout(size_hint_y=None, height=dp(200), padding=dp(10))
        with raw_box.canvas.before:
            Color(*COLORS['surface'])
            RoundedRectangle(pos=raw_box.pos, size=raw_box.size, radius=[dp(8)])
        raw_box.bind(pos=lambda i,p: setattr(i.canvas.before.children[2], 'pos', p),
                     size=lambda i,s: setattr(i.canvas.before.children[2], 'size', s))
                     
        txt = Label(
            text=raw_text,
            color=(0.3, 0.3, 0.3, 1),
            font_size=dp(12),
            text_size=(None, None),
            halign='center',
            valign='top'
        )
        txt.bind(width=lambda *x: setattr(txt, 'text_size', (txt.width, None)))
        
        raw_scroll = ScrollView()
        raw_scroll.add_widget(txt)
        raw_box.add_widget(raw_scroll)
        self.container.add_widget(raw_box)

    def _render_error(self, msg):
        self.container.clear_widgets()
        # Back Button
        btn_back = Button(
            text='< Back', 
            color=COLORS['primary'],
            size_hint_y=None,
            height=dp(50)
        )
        btn_back.bind(on_press=lambda x: setattr(self.manager, 'current', 'home'))
        self.container.add_widget(btn_back)
        
        self.container.add_widget(Label(text="⚠ Error", color=COLORS['divider'], font_size=dp(40), size_hint_y=None, height=dp(100)))
        self.container.add_widget(Label(text=msg, color=COLORS['primary'], halign='center'))

class ReceiptScannerApp(App):
    def build(self):
        Window.clearcolor = COLORS['bg']
        sm = ScreenManager()
        sm.add_widget(HomeScreen())
        sm.add_widget(CameraScreen())
        sm.add_widget(UploadScreen())
        sm.add_widget(ResultsScreen())
        return sm

if __name__ == '__main__':
    ReceiptScannerApp().run()
