// Controles nativos usados pela janela do instalador da Divine Prisma.
// C# 5: é o que o PowerShell 5.1 compila (sem ?., sem $"", sem inicializador de propriedade).
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;

namespace Divine
{
    public static class Pal
    {
        public static readonly Color Bg         = ColorTranslator.FromHtml("#10151D");
        public static readonly Color Surface    = ColorTranslator.FromHtml("#171F2A");
        public static readonly Color Surface2   = ColorTranslator.FromHtml("#202B3A");
        public static readonly Color Line       = ColorTranslator.FromHtml("#293646");
        public static readonly Color LineStrong = ColorTranslator.FromHtml("#3A4A5E");
        public static readonly Color Text       = ColorTranslator.FromHtml("#F2F4F8");
        public static readonly Color Soft       = ColorTranslator.FromHtml("#CBD5E2");
        public static readonly Color Mute       = ColorTranslator.FromHtml("#A6B6C8");
        public static readonly Color Gold       = ColorTranslator.FromHtml("#EDC477");
        public static readonly Color GoldText   = ColorTranslator.FromHtml("#FFE0A0");
        public static readonly Color GoldDeep   = ColorTranslator.FromHtml("#C9A05C");
        public static readonly Color OnGold     = ColorTranslator.FromHtml("#1D160E");
        public static readonly Color Success    = ColorTranslator.FromHtml("#79CEA8");
        public static readonly Color Danger     = ColorTranslator.FromHtml("#FF9498");
        public static readonly Color PreviewDarkStart = ColorTranslator.FromHtml("#2A3C52");
        public static readonly Color PreviewDarkEnd   = ColorTranslator.FromHtml("#172332");
        public static readonly Color PreviewDarkLine  = ColorTranslator.FromHtml("#36485D");
        public static readonly Color PreviewLightStart = ColorTranslator.FromHtml("#DFE6E7");
        public static readonly Color PreviewLightEnd   = ColorTranslator.FromHtml("#BBCBD4");
        public static readonly Color PreviewLightLine  = ColorTranslator.FromHtml("#CBD7DB");
        public static readonly Color PreviewLightText  = ColorTranslator.FromHtml("#34475B");

        public static Color Mix(Color a, Color b, double t)
        {
            return Color.FromArgb((int)(a.R + (b.R - a.R) * t), (int)(a.G + (b.G - a.G) * t), (int)(a.B + (b.B - a.B) * t));
        }
        public static Color Alpha(Color c, int a) { return Color.FromArgb(a, c.R, c.G, c.B); }
    }

    public static class Gfx
    {
        public static GraphicsPath Round(RectangleF r, float rad)
        {
            var p = new GraphicsPath();
            float d = Math.Min(rad * 2, Math.Min(r.Width, r.Height));
            if (d <= 0) { p.AddRectangle(r); return p; }
            p.AddArc(r.X, r.Y, d, d, 180, 90);
            p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90);
            p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
            p.CloseFigure();
            return p;
        }

        public static void Smooth(Graphics g)
        {
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            g.InterpolationMode = InterpolationMode.HighQualityBicubic;
            g.TextRenderingHint = TextRenderingHint.AntiAlias;
        }

        public static void DrawText(Graphics g, string text, Font font, RectangleF box, Color colour,
                                    StringAlignment alignment, bool wrap = false)
        {
            using (var brush = new SolidBrush(colour))
            using (var format = new StringFormat(StringFormat.GenericTypographic))
            {
                format.Alignment = alignment;
                format.LineAlignment = StringAlignment.Center;
                if (!wrap) format.FormatFlags |= StringFormatFlags.NoWrap;
                format.FormatFlags |= StringFormatFlags.LineLimit;
                format.Trimming = StringTrimming.EllipsisCharacter;
                g.DrawString(text, font, brush, box, format);
            }
        }

        [DllImport("dwmapi.dll")]
        static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int value, int size);
        [DllImport("user32.dll")]
        static extern bool DestroyIcon(IntPtr handle);

        public static Icon MakeIcon(Image artwork)
        {
            using (var thumbnail = new Bitmap(artwork, 32, 32))
            {
                IntPtr handle = thumbnail.GetHicon();
                try { return (Icon)Icon.FromHandle(handle).Clone(); }
                finally { DestroyIcon(handle); }
            }
        }

        // Barra de título escura (Windows 10 20H1+) e na cor do fundo (Windows 11). Falha calada nos antigos.
        public static void DarkTitleBar(IntPtr hwnd, Color caption)
        {
            try
            {
                int on = 1;
                if (DwmSetWindowAttribute(hwnd, 20, ref on, 4) != 0) DwmSetWindowAttribute(hwnd, 19, ref on, 4);
                int bgr = caption.R | (caption.G << 8) | (caption.B << 16);
                DwmSetWindowAttribute(hwnd, 35, ref bgr, 4);
                int txt = Pal.Text.R | (Pal.Text.G << 8) | (Pal.Text.B << 16);
                DwmSetWindowAttribute(hwnd, 36, ref txt, 4);
            }
            catch { }
        }
    }

    public sealed class InstallerFonts : IDisposable
    {
        const uint Private = 0x10;
        readonly PrivateFontCollection fonts = new PrivateFontCollection();
        readonly List<string> registrations = new List<string>();

        [DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
        static extern int AddFontResourceEx(string file, uint flags, IntPtr reserved);
        [DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
        static extern bool RemoveFontResourceEx(string file, uint flags, IntPtr reserved);

        public InstallerFonts(string folder)
        {
            foreach (string filename in new[] { "MonaSans-Regular.ttf", "MonaSans-SemiBold.ttf", "MonaSans-Bold.ttf" })
            {
                string file = Path.Combine(folder, filename);
                if (!File.Exists(file)) continue;
                fonts.AddFontFile(file);
                if (AddFontResourceEx(file, Private, IntPtr.Zero) > 0) registrations.Add(file);
            }
        }

        public Font Create(float px, int weight)
        {
            string name = weight == 600 ? "Mona Sans SemiBold" : "Mona Sans";
            FontStyle style = weight == 700 ? FontStyle.Bold : FontStyle.Regular;
            foreach (FontFamily family in fonts.Families)
                if (string.Equals(family.Name, name, StringComparison.OrdinalIgnoreCase) && family.IsStyleAvailable(style))
                    return new Font(family, px, style, GraphicsUnit.Pixel);
            return new Font("Segoe UI", px, weight == 400 ? FontStyle.Regular : FontStyle.Bold, GraphicsUnit.Pixel);
        }

        public void Dispose()
        {
            fonts.Dispose();
            foreach (string file in registrations) RemoveFontResourceEx(file, Private, IntPtr.Zero);
            registrations.Clear();
        }
    }

    public enum Kind { Primary, Secondary, Ghost, Option }

    public class DvLabel : Control
    {
        public bool Wrap;

        public DvLabel()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true);
            AccessibleRole = AccessibleRole.StaticText;
            TabStop = false;
        }

        protected override void OnTextChanged(EventArgs e)
        {
            AccessibleName = Text;
            Invalidate();
            base.OnTextChanged(e);
        }

        public int HeightForWidth()
        {
            using (Graphics g = CreateGraphics())
            {
                Gfx.Smooth(g);
                using (var format = new StringFormat(StringFormat.GenericTypographic))
                    return (int)Math.Ceiling(g.MeasureString(Text, Font, Math.Max(1, Width), format).Height) + 4;
            }
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(BackColor);
            Gfx.Smooth(g);
            Gfx.DrawText(g, Text, Font, ClientRectangle, ForeColor, StringAlignment.Near, Wrap);
        }
    }

    // Mantém o editor nativo e a navegação por teclado, com antialias sem subpixels de cor.
    public class DvTextBox : TextBox
    {
        const uint AntiAliasedQuality = 4;
        const int SetFontMessage = 0x0030;
        IntPtr nativeFont;

        [DllImport("gdi32.dll", CharSet = CharSet.Unicode)]
        static extern IntPtr CreateFont(int height, int width, int escapement, int orientation, int weight,
                                       uint italic, uint underline, uint strikeout, uint charset, uint outputPrecision,
                                       uint clippingPrecision, uint quality, uint pitchAndFamily, string family);
        [DllImport("gdi32.dll")]
        static extern bool DeleteObject(IntPtr handle);
        [DllImport("user32.dll", CharSet = CharSet.Unicode)]
        static extern IntPtr SendMessage(IntPtr handle, int message, IntPtr value, IntPtr redraw);

        void ApplyFont()
        {
            if (!IsHandleCreated) return;
            int height;
            using (var g = CreateGraphics()) height = -(int)Math.Round(Font.SizeInPoints * g.DpiY / 72f);
            IntPtr next = CreateFont(height, 0, 0, 0, Font.Bold ? 700 : 400, Font.Italic ? 1u : 0u,
                                     0, 0, Font.GdiCharSet, 0, 0, AntiAliasedQuality, 0, Font.Name);
            if (next == IntPtr.Zero) return;
            SendMessage(Handle, SetFontMessage, next, new IntPtr(1));
            if (nativeFont != IntPtr.Zero) DeleteObject(nativeFont);
            nativeFont = next;
        }

        protected override void OnHandleCreated(EventArgs e) { base.OnHandleCreated(e); ApplyFont(); }
        protected override void OnFontChanged(EventArgs e) { base.OnFontChanged(e); ApplyFont(); }
        protected override void OnHandleDestroyed(EventArgs e)
        {
            base.OnHandleDestroyed(e);
            if (nativeFont != IntPtr.Zero) DeleteObject(nativeFont);
            nativeFont = IntPtr.Zero;
        }
    }

    // Botão arredondado. Kind=Option vira botão de opção (grupo = mesmo Parent + mesmo Group).
    public class DvButton : Control
    {
        bool hover, down, isChecked;
        public Kind Kind;
        public string Group;
        public Image Picture;
        public Color Swatch;
        public int Radius;

        public event EventHandler CheckedChanged;

        public DvButton()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer |
                     ControlStyles.ResizeRedraw | ControlStyles.Selectable, true);
            Radius = 9;
            TabStop = true;
            ForeColor = Pal.Text;
        }

        public bool Checked
        {
            get { return isChecked; }
            set
            {
                if (isChecked == value) return;
                isChecked = value;
                if (value && Parent != null)
                    foreach (Control c in Parent.Controls)
                    {
                        var b = c as DvButton;
                        if (b != null && b != this && b.Kind == Kind.Option && b.Group == Group) b.Checked = false;
                    }
                Invalidate();
                if (CheckedChanged != null) CheckedChanged(this, EventArgs.Empty);
            }
        }

        protected override void OnMouseEnter(EventArgs e) { hover = true; Invalidate(); base.OnMouseEnter(e); }
        protected override void OnMouseLeave(EventArgs e) { hover = false; down = false; Invalidate(); base.OnMouseLeave(e); }
        protected override void OnMouseDown(MouseEventArgs e) { if (e.Button == MouseButtons.Left) { down = true; Focus(); Invalidate(); } base.OnMouseDown(e); }
        protected override void OnMouseUp(MouseEventArgs e) { down = false; Invalidate(); base.OnMouseUp(e); }
        protected override void OnEnabledChanged(EventArgs e) { Invalidate(); base.OnEnabledChanged(e); }
        protected override void OnGotFocus(EventArgs e) { Invalidate(); base.OnGotFocus(e); }
        protected override void OnLostFocus(EventArgs e) { Invalidate(); base.OnLostFocus(e); }
        protected override void OnTextChanged(EventArgs e) { Invalidate(); base.OnTextChanged(e); }

        protected override void OnClick(EventArgs e)
        {
            if (!Enabled) return;
            if (Kind == Kind.Option) Checked = true;
            base.OnClick(e);
        }

        protected override AccessibleObject CreateAccessibilityInstance() { return new ButtonAccess(this); }
        class ButtonAccess : ControlAccessibleObject
        {
            readonly DvButton button;
            public ButtonAccess(DvButton owner) : base(owner) { button = owner; }
            public override AccessibleRole Role { get { return button.Kind == Kind.Option ? AccessibleRole.RadioButton : AccessibleRole.PushButton; } }
            public override AccessibleStates State { get { return base.State | (button.Checked ? AccessibleStates.Checked : AccessibleStates.None); } }
            public override void DoDefaultAction() { button.OnClick(EventArgs.Empty); }
        }

        protected override bool IsInputKey(Keys k)
        {
            Keys key = k & Keys.KeyCode;
            return key == Keys.Enter || key == Keys.Space || (Kind == Kind.Option &&
                (key == Keys.Left || key == Keys.Right || key == Keys.Up || key == Keys.Down)) || base.IsInputKey(k);
        }

        protected override void OnKeyDown(KeyEventArgs e)
        {
            if (Kind == Kind.Option && Parent != null &&
                (e.KeyCode == Keys.Left || e.KeyCode == Keys.Right || e.KeyCode == Keys.Up || e.KeyCode == Keys.Down))
            {
                var choices = new List<DvButton>();
                foreach (Control control in Parent.Controls)
                {
                    var option = control as DvButton;
                    if (option != null && option.Kind == Kind.Option && option.Group == Group && option.Enabled && option.Visible)
                        choices.Add(option);
                }
                if (choices.Count > 1)
                {
                    int step = e.KeyCode == Keys.Left || e.KeyCode == Keys.Up ? -1 : 1;
                    DvButton next = choices[(choices.IndexOf(this) + choices.Count + step) % choices.Count];
                    next.Checked = true;
                    next.Focus();
                    e.Handled = true;
                }
            }
            base.OnKeyDown(e);
        }
        protected override void OnKeyUp(KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Enter || e.KeyCode == Keys.Space) OnClick(EventArgs.Empty);
            base.OnKeyUp(e);
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(Parent != null ? Parent.BackColor : Pal.Bg);
            Gfx.Smooth(g);

            Color fill, border, text;
            float bw = 1f;
            if (!Enabled)
            {
                fill = Pal.Surface2; border = Pal.Line; text = Pal.Mute;
            }
            else if (Kind == Kind.Primary)
            {
                fill = down ? Pal.GoldDeep : hover ? Pal.GoldText : Pal.Gold; border = fill; text = Pal.OnGold;
            }
            else if (Kind == Kind.Ghost)
            {
                fill = hover ? Pal.Surface2 : (Parent != null ? Parent.BackColor : Pal.Bg); border = fill; text = hover ? Pal.Text : Pal.Soft;
            }
            else if (Kind == Kind.Option && isChecked)
            {
                fill = Pal.Mix(Pal.Surface, Pal.Gold, 0.11); border = Pal.Gold; text = Pal.GoldText; bw = 1.25f;
            }
            else
            {
                fill = hover ? Pal.Surface2 : Pal.Surface; border = hover ? Pal.GoldDeep : (Kind == Kind.Option ? Pal.Line : Pal.LineStrong);
                text = Kind == Kind.Option ? Pal.Soft : Pal.Text;
            }

            var r = new RectangleF(bw / 2, bw / 2, Width - bw - 0.5f, Height - bw - 0.5f);
            using (var p = Gfx.Round(r, Radius))
            {
                using (var b = new SolidBrush(fill)) g.FillPath(b, p);
                using (var pen = new Pen(border, bw)) g.DrawPath(pen, p);
            }

            if (Focused && ShowFocusCues)
                using (var p = Gfx.Round(new RectangleF(3, 3, Width - 7, Height - 7), Math.Max(Radius - 3, 2)))
                using (var pen = new Pen(Pal.GoldText, 2f)) g.DrawPath(pen, p);

            if (!Swatch.IsEmpty)
            {
                const int diameter = 16;
                float cx = (Width - diameter) / 2f;
                using (var b = new SolidBrush(Swatch)) g.FillEllipse(b, cx, 9, diameter, diameter);
                using (var p = new Pen(Pal.Alpha(Pal.Text, 74))) g.DrawEllipse(p, cx, 9, diameter, diameter);
                Gfx.DrawText(g, Text, Font, new RectangleF(2, 27, Width - 4, Height - 27), text, StringAlignment.Center);
            }
            else if (Picture != null)
            {
                int side = Math.Min(38, Height - 14);
                g.DrawImage(Picture, 10, (Height - side) / 2, side, side);
                Gfx.DrawText(g, Text, Font, new RectangleF(side + 14, 0, Width - side - 20, Height), text, StringAlignment.Near);
            }
            else
            {
                Gfx.DrawText(g, Text, Font, new RectangleF(4, 0, Width - 8, Height), text, StringAlignment.Center);
            }
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing && Picture != null) { Picture.Dispose(); Picture = null; }
            base.Dispose(disposing);
        }
    }

    // Chave liga/desliga com texto ao lado (quebra linha).
    public class DvToggle : Control
    {
        bool hover, isChecked;
        public event EventHandler CheckedChanged;

        public DvToggle()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer |
                     ControlStyles.ResizeRedraw | ControlStyles.Selectable, true);
            TabStop = true; ForeColor = Pal.Soft;
        }

        public bool Checked
        {
            get { return isChecked; }
            set { if (isChecked == value) return; isChecked = value; Invalidate(); if (CheckedChanged != null) CheckedChanged(this, EventArgs.Empty); }
        }

        protected override void OnClick(EventArgs e) { Focus(); Checked = !Checked; base.OnClick(e); }
        protected override void OnMouseEnter(EventArgs e) { hover = true; Invalidate(); base.OnMouseEnter(e); }
        protected override void OnMouseLeave(EventArgs e) { hover = false; Invalidate(); base.OnMouseLeave(e); }
        protected override void OnGotFocus(EventArgs e) { Invalidate(); base.OnGotFocus(e); }
        protected override void OnLostFocus(EventArgs e) { Invalidate(); base.OnLostFocus(e); }
        protected override bool IsInputKey(Keys k) { return k == Keys.Space || base.IsInputKey(k); }
        protected override void OnKeyUp(KeyEventArgs e) { if (e.KeyCode == Keys.Space) OnClick(EventArgs.Empty); base.OnKeyUp(e); }

        protected override AccessibleObject CreateAccessibilityInstance() { return new ToggleAccess(this); }
        class ToggleAccess : ControlAccessibleObject
        {
            readonly DvToggle toggle;
            public ToggleAccess(DvToggle owner) : base(owner) { toggle = owner; }
            public override AccessibleRole Role { get { return AccessibleRole.CheckButton; } }
            public override AccessibleStates State { get { return base.State | (toggle.Checked ? AccessibleStates.Checked : AccessibleStates.None); } }
            public override void DoDefaultAction() { if (toggle.Enabled) toggle.OnClick(EventArgs.Empty); }
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            var bg = Parent != null ? Parent.BackColor : Pal.Bg;
            g.Clear(bg);
            Gfx.Smooth(g);
            const int tw = 36, th = 20;
            int ty = (Height - th) / 2;
            var track = new RectangleF(1, ty, tw, th);
            using (var p = Gfx.Round(track, th / 2f))
            {
                using (var b = new SolidBrush(isChecked ? Pal.Gold : (hover ? Pal.Surface2 : Pal.Surface))) g.FillPath(b, p);
                using (var pen = new Pen(isChecked ? Pal.Gold : (hover ? Pal.GoldDeep : Pal.LineStrong), 1f)) g.DrawPath(pen, p);
            }
            float k = th - 8;
            float kx = isChecked ? track.Right - k - 4 : track.X + 4;
            using (var b = new SolidBrush(isChecked ? Pal.OnGold : Pal.Soft)) g.FillEllipse(b, kx, ty + 4, k, k);
            if (Focused && ShowFocusCues)
                using (var p = Gfx.Round(new RectangleF(-1, ty - 2, tw + 4, th + 4), (th + 4) / 2f))
                using (var pen = new Pen(Pal.GoldText, 2f)) g.DrawPath(pen, p);
            Gfx.DrawText(g, Text, Font, new RectangleF(tw + 12, 0, Width - tw - 12, Height), ForeColor, StringAlignment.Near);
        }
    }

    // Painel arredondado com borda (o "card" do site).
    public class DvCard : Panel
    {
        public int Radius;
        public Color Border;
        public DvCard()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true);
            Radius = 10; BackColor = Pal.Surface; Border = Pal.Line;
        }
        protected override void OnPaintBackground(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(Parent != null ? Parent.BackColor : Pal.Bg);
            Gfx.Smooth(g);
            using (var p = Gfx.Round(new RectangleF(0.5f, 0.5f, Width - 1.5f, Height - 1.5f), Radius))
            {
                using (var b = new SolidBrush(BackColor)) g.FillPath(b, p);
                using (var pen = new Pen(Border, 1f)) g.DrawPath(pen, p);
            }
        }
    }

    // Linha de estado: ponto colorido + texto, um depois do outro.
    public class DvStatus : Control
    {
        readonly List<KeyValuePair<string, Color>> items = new List<KeyValuePair<string, Color>>();
        public DvStatus()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true);
            ForeColor = Pal.Soft;
            AccessibleRole = AccessibleRole.StatusBar;
        }
        public void Clear() { items.Clear(); AccessibleName = ""; Invalidate(); }
        public void Add(string text, Color dot)
        {
            items.Add(new KeyValuePair<string, Color>(text, dot));
            AccessibleName = string.IsNullOrEmpty(AccessibleName) ? text : AccessibleName + ". " + text;
            Invalidate();
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            var bg = Parent != null ? Parent.BackColor : Pal.Bg;
            g.Clear(bg);
            Gfx.Smooth(g);
            int x = 2, y = 0;
            int lh = Font.Height + 4;
            foreach (var it in items)
            {
                int width = (int)Math.Ceiling(g.MeasureString(it.Key, Font, int.MaxValue, StringFormat.GenericTypographic).Width);
                if (x > 2 && x + 14 + width > Width) { x = 2; y += lh; }
                using (var b = new SolidBrush(it.Value)) g.FillEllipse(b, x, y + (lh - 8) / 2f, 8, 8);
                Gfx.DrawText(g, it.Key, Font, new RectangleF(x + 14, y, Width - x - 14, lh), ForeColor, StringAlignment.Near);
                x += 14 + width + 20;
            }
        }
    }

    public class DvPreview : Control
    {
        Image main;
        Image[] details = new Image[0];
        string[] labels = new string[0];

        public string DarkLabel = "Fundo escuro";
        public string LightLabel = "Fundo claro";

        public DvPreview()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint |
                     ControlStyles.OptimizedDoubleBuffer | ControlStyles.ResizeRedraw, true);
            AccessibleRole = AccessibleRole.Graphic;
            TabStop = false;
        }

        public void ShowCursors(Image selected, Image[] examples, string[] names)
        {
            ReleaseImages();
            main = selected;
            details = examples;
            labels = names;
            Invalidate();
        }

        static void DrawUnscaledCentered(Graphics g, Image image, Rectangle area)
        {
            if (image == null) return;
            g.DrawImageUnscaled(image, area.Left + (area.Width - image.Width) / 2,
                                area.Top + (area.Height - image.Height) / 2);
        }

        static void Surface(Graphics g, Rectangle bounds, Color top, Color bottom, Color border)
        {
            var edges = new RectangleF(bounds.X + 0.5f, bounds.Y + 0.5f, bounds.Width - 1, bounds.Height - 1);
            using (var path = Gfx.Round(edges, 10))
            using (var fill = new LinearGradientBrush(bounds, top, bottom, 35f))
            using (var pen = new Pen(border))
            {
                g.FillPath(fill, path);
                g.DrawPath(pen, path);
            }
        }

        void DrawMain(Graphics g, Rectangle tile, bool light)
        {
            Color top = light ? Pal.PreviewLightStart : Pal.PreviewDarkStart;
            Color bottom = light ? Pal.PreviewLightEnd : Pal.PreviewDarkEnd;
            Color border = light ? Pal.PreviewLightLine : Pal.PreviewDarkLine;
            Color text = light ? Pal.PreviewLightText : Pal.Soft;
            Surface(g, tile, top, bottom, border);
            Gfx.DrawText(g, light ? LightLabel : DarkLabel, Font,
                new RectangleF(tile.X + 10, tile.Y + 8, tile.Width - 20, 20), text, StringAlignment.Near);
            DrawUnscaledCentered(g, main, new Rectangle(tile.X, tile.Y + 24, tile.Width, tile.Height - 26));
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(Parent != null ? Parent.BackColor : Pal.Surface);
            if (Width < 80 || Height < 100) return;
            Gfx.Smooth(g);

            const int gap = 8;
            int topHeight = Height - 82;
            int tileWidth = (Width - gap) / 2;
            DrawMain(g, new Rectangle(0, 0, tileWidth, topHeight), false);
            DrawMain(g, new Rectangle(tileWidth + gap, 0, Width - tileWidth - gap, topHeight), true);

            if (details.Length == 0) return;
            int sampleWidth = (Width - (details.Length - 1) * gap) / details.Length;
            for (int i = 0; i < details.Length; i++)
            {
                int x = i * (sampleWidth + gap);
                int width = i == details.Length - 1 ? Width - x : sampleWidth;
                Rectangle icon = new Rectangle(x, topHeight + 12, width, 48);
                Surface(g, icon, Pal.Surface2, Pal.Surface2, Pal.Line);
                DrawUnscaledCentered(g, details[i], icon);
                Gfx.DrawText(g, labels[i], Font, new RectangleF(x, icon.Bottom + 3, width, 19), Pal.Mute, StringAlignment.Center);
            }
        }

        void ReleaseImages()
        {
            if (main != null) { main.Dispose(); main = null; }
            foreach (Image detail in details) if (detail != null) detail.Dispose();
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing) { ReleaseImages(); details = new Image[0]; }
            base.Dispose(disposing);
        }
    }
}
