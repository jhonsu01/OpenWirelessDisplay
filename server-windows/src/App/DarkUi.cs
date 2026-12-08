using System;
using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Interop;
using System.Windows.Media;
using OpenWirelessDisplay.Core;

namespace OpenWirelessDisplay;

/// <summary>Barra de titulo oscura nativa (Windows 10 20H1+ / Windows 11).</summary>
internal static class DarkTitleBar
{
    public static void Apply(Window window)
    {
        try
        {
            var hwnd = new WindowInteropHelper(window).Handle;
            int useDark = 1;
            // 20 = DWMWA_USE_IMMERSIVE_DARK_MODE; 19 = builds previas de Windows 10.
            if (DwmSetWindowAttribute(hwnd, 20, ref useDark, sizeof(int)) != 0)
                DwmSetWindowAttribute(hwnd, 19, ref useDark, sizeof(int));
        }
        catch { /* dwmapi no disponible: ignorar */ }
    }

    [DllImport("dwmapi.dll", SetLastError = true)]
    private static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int attrValue, int attrSize);
}

/// <summary>
/// Dialogo modal con el tema oscuro de la app (sustituye a MessageBox, que siempre sale en claro).
/// </summary>
internal static class DarkDialog
{
    /// <summary>Muestra el dialogo. Con <paramref name="yesNo"/> devuelve true si se acepta.</summary>
    public static bool Show(Window? owner, string title, string message, bool yesNo)
    {
        var app = Application.Current;
        var win = new Window
        {
            Title = title,
            Owner = owner,
            SizeToContent = SizeToContent.WidthAndHeight,
            ResizeMode = ResizeMode.NoResize,
            WindowStartupLocation = owner != null ? WindowStartupLocation.CenterOwner : WindowStartupLocation.CenterScreen,
            ShowInTaskbar = false,
            Background = (Brush)app.FindResource("BgBrush"),
            Foreground = (Brush)app.FindResource("TextBrush"),
            FontFamily = new FontFamily("Segoe UI"),
        };
        win.SourceInitialized += (_, _) => DarkTitleBar.Apply(win);

        var card = new Border
        {
            Style = (Style)app.FindResource("Card"),
            Margin = new Thickness(16),
        };
        var stack = new StackPanel { MaxWidth = 460 };
        stack.Children.Add(new TextBlock
        {
            Text = message,
            TextWrapping = TextWrapping.Wrap,
            FontSize = 13,
            LineHeight = 20,
            Foreground = (Brush)app.FindResource("TextBrush"),
            Margin = new Thickness(0, 0, 0, 16),
        });

        var buttons = new StackPanel { Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Right };
        bool result = false;
        var accent = (Style)app.FindResource("AccentButton");
        var ok = new Button { Content = yesNo ? Loc.T("dlg.yes") : "OK", Style = accent, MinWidth = 96, IsDefault = true };
        ok.Click += (_, _) => { result = true; win.Close(); };
        if (yesNo)
        {
            var no = new Button { Content = Loc.T("dlg.no"), Style = accent, MinWidth = 96, Margin = new Thickness(0, 0, 8, 0), IsCancel = true };
            no.Click += (_, _) => { result = false; win.Close(); };
            buttons.Children.Add(no);
        }
        buttons.Children.Add(ok);
        stack.Children.Add(buttons);
        card.Child = stack;
        win.Content = card;
        win.ShowDialog();
        return result;
    }
}
